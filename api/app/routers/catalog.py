from fastapi import APIRouter, HTTPException, status

from app import storage
from app.schemas import Club, ClubCreate, ErrorResponse, Room

router = APIRouter(prefix="/api", tags=["Справочники"])

CLUB_NOT_FOUND = {404: {"model": ErrorResponse, "description": "Клуб не найден"}}
CLUB_CONFLICT = {409: {"model": ErrorResponse, "description": "Конфликт данных клуба"}}


def _get_club_or_404(club_id: int) -> dict:
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    return club


def _ensure_unique_club_name(name: str, exclude_id: int | None = None) -> None:
    target = name.casefold()
    for club in storage.CLUBS.values():
        if club["id"] != exclude_id and club["name"].casefold() == target:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Клуб с названием «{club['name']}» уже существует",
            )


@router.get("/clubs", response_model=list[Club], summary="Клубы")
def list_clubs():
    """Возвращает список всех студенческих клубов."""
    return list(storage.CLUBS.values())


@router.get(
    "/clubs/{club_id}",
    response_model=Club,
    responses=CLUB_NOT_FOUND,
    summary="Один клуб",
)
def get_club(club_id: int):
    """Возвращает информацию о клубе по его идентификатору."""
    return _get_club_or_404(club_id)


@router.post(
    "/clubs",
    response_model=Club,
    status_code=status.HTTP_201_CREATED,
    responses=CLUB_CONFLICT,
    summary="Создать клуб",
)
def create_club(payload: ClubCreate):
    """Создаёт новый клуб. Название должно быть уникальным без учёта регистра."""
    _ensure_unique_club_name(payload.name)
    club = {"id": storage.next_club_id(), "name": payload.name}
    storage.CLUBS[club["id"]] = club
    return club


@router.patch(
    "/clubs/{club_id}",
    response_model=Club,
    responses={**CLUB_NOT_FOUND, **CLUB_CONFLICT},
    summary="Переименовать клуб",
)
def update_club(club_id: int, payload: ClubCreate):
    """Переименовывает существующий клуб с проверкой уникальности названия."""
    club = _get_club_or_404(club_id)
    _ensure_unique_club_name(payload.name, exclude_id=club_id)
    club["name"] = payload.name
    return club


@router.delete(
    "/clubs/{club_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**CLUB_NOT_FOUND, **CLUB_CONFLICT},
    summary="Удалить клуб",
)
def delete_club(club_id: int):
    """Удаляет клуб, если к нему не привязано ни одного мероприятия."""
    _get_club_or_404(club_id)
    events_count = sum(1 for event in storage.EVENTS.values() if event["club_id"] == club_id)
    if events_count > 0:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Нельзя удалить клуб: у него есть мероприятия ({events_count})",
        )
    del storage.CLUBS[club_id]


@router.get("/rooms", response_model=list[Room], summary="Аудитории")
def list_rooms():
    """Возвращает список доступных аудиторий."""
    return list(storage.ROOMS.values())
