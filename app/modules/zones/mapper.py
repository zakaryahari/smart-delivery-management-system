from app.modules.zones.model import Zone
from app.modules.zones.schema import ZoneResponse


def to_response(obj: Zone) -> ZoneResponse:
    return ZoneResponse(
        id=obj.id,
        nom=obj.nom,
        code_postal=obj.code_postal,
    )
