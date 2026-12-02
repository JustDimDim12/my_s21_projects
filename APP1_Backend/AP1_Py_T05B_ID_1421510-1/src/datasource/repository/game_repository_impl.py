from uuid import UUID
from sqlalchemy import select, or_, and_, case, union_all, func, Float

from domain.model.game import Game, GameState, WinPercent
from datasource.database import get_session
from datasource.mapper.game_mapper import GameMapper
from datasource.model.game_entity import GameEntity, WinPercentEntity
from datasource.repository.game_repository import GameRepository, WinPercentRepository

class WinPercentRepositoryImpl(WinPercentRepository):
    def get_leaderboard(self, n: int) -> list[WinPercent]:
        creator_games = select(
            GameEntity.user_uuid.label("user_uuid"),
            case(
                (GameEntity.state == GameState.WIN.value,
                    case(
                        (GameEntity.winner_uuid == GameEntity.user_uuid, 1),
                        else_=0,
                    ),
                ),
                else_=0,
            ).label("wins"),

            case(
                (GameEntity.state == GameState.WIN.value,
                    case(
                        (GameEntity.winner_uuid != GameEntity.user_uuid, 1),
                        else_=0,
                    ),
                ),
                else_=0,
            ).label("losses"),

            case(
                (GameEntity.state == GameState.DRAW.value, 1),
                else_=0,
            ).label("draws"),
        ).where(
            GameEntity.state.in_(
                (GameState.WIN.value, GameState.DRAW.value)
            )
        )

        opponent_games = select(
            GameEntity.opponent_uuid.label("user_uuid"),
            case(
                (GameEntity.state == GameState.WIN.value,
                    case(
                        (GameEntity.winner_uuid == GameEntity.opponent_uuid, 1),
                        else_=0,
                    ),
                ),
                else_=0,
            ).label("wins"),

            case(
                (GameEntity.state == GameState.WIN.value,
                    case(
                        (GameEntity.winner_uuid != GameEntity.opponent_uuid, 1),
                        else_=0,
                    ),
                ),
                else_=0,
            ).label("losses"),

            case(
                (GameEntity.state == GameState.DRAW.value, 1),
                else_=0,
            ).label("draws"),
        ).where(
            GameEntity.state.in_(
                (GameState.WIN.value, GameState.DRAW.value)
            ),
            GameEntity.opponent_uuid.is_not(None),
        )

        all_games = union_all(creator_games, opponent_games).subquery()

        stats = (select(
                all_games.c.user_uuid,
                func.sum(all_games.c.wins).label("wins"),
                func.sum(all_games.c.losses).label("losses"),
                func.sum(all_games.c.draws).label("draws"),
            ).group_by(all_games.c.user_uuid)
            .subquery()
        )

        denominator = stats.c.losses + stats.c.draws
        win_percent = (stats.c.wins.cast(Float) / func.nullif(denominator, 0))

        stmt = (select(
                stats.c.user_uuid,
                win_percent.label("win_ratio")
            ).where(denominator > 0)
            .order_by(win_percent.desc(), stats.c.user_uuid)
            .limit(n)
        )

        with get_session() as session:
            rows = session.execute(stmt).all()

            return [WinPercent(user_uuid=UUID(row.user_uuid), win_percent=float(row.win_ratio)) for row in rows]

class GameRepositoryImpl(GameRepository):
    def save(self, game: Game) -> None:
        entity = GameMapper.to_entity(game)

        with get_session() as session:
            session.merge(entity)

    def get(self, game_uuid: UUID) -> Game | None:
        with get_session() as session:
            stmt = select(GameEntity).where(GameEntity.uuid == str(game_uuid))
            entity = session.execute(stmt).scalar_one_or_none()

            if entity is None:
                return None

            return GameMapper.to_domain(entity)

    def find_available(self, exclude_user_uuid: UUID) -> list[Game]:
        with (get_session() as session):
            stmt = (select(GameEntity)
                .where(
                    GameEntity.state == GameState.WAIT.value,
                    GameEntity.opponent_uuid.is_(None),
                    GameEntity.user_uuid != str(exclude_user_uuid)
                )
                .order_by(GameEntity.made.desc())
            )
            entities = session.execute(stmt).scalars().all()

            return [GameMapper.to_domain(e) for e in entities]

    def find_by_creator(self, user_uuid: UUID) -> list[Game]:
        with get_session() as session:
            stmt = (
                select(GameEntity)
                .where(
                    GameEntity.user_uuid == str(user_uuid),
                    GameEntity.state.notin_((
                        GameState.WIN.value,
                        GameState.DRAW.value,
                    )),
                )
                .order_by(GameEntity.made.desc())
            )

            entities = session.execute(stmt).scalars().all()

            return [GameMapper.to_domain(e) for e in entities]

    def find_ended_games(self, user_uuid: UUID) -> list[Game]:
        with get_session() as session:
            user_id = str(user_uuid)
            stmt = (
                select(GameEntity)
                .where(
                    or_(
                        and_(
                            GameEntity.state == GameState.WIN.value,
                            GameEntity.winner_uuid == user_id,
                        ),

                        and_(
                            GameEntity.state == GameState.DRAW.value,
                            or_(
                                GameEntity.user_uuid == user_id,
                                GameEntity.opponent_uuid == user_id,
                            ),
                        ),
                    )
                )
                .order_by(GameEntity.made.desc())
            )

            entities = session.execute(stmt).scalars().all()

            return [GameMapper.to_domain(e) for e in entities]

    def delete(self, game_uuid: UUID) -> bool:
        with get_session() as session:
            entity = session.get(GameEntity, str(game_uuid))

            if entity is None:
                return False

            session.delete(entity)
            return True