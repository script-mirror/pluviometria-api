from app.modules.raw_rain_map.controller import RawRainMapController

router = RawRainMapController().router
__all__ = ["router"]
