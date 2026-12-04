from datetime import datetime
from zoneinfo import ZoneInfo


class TimeService:
    @staticmethod
    def now_cairo():
        return datetime.now(ZoneInfo("Africa/Cairo")).replace(tzinfo=None)

    @staticmethod
    def get_cairo_date():
        return TimeService.now_cairo().date()   