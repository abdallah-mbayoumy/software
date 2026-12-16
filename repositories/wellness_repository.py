from datetime import date
from models import db, WaterLog, BodyMeasurement
from repositories.base import BaseRepository


class WellnessRepository(BaseRepository):
    """Repository for FR-23 Water Intake Logs and FR-25 Body Measurements."""

    def __init__(self):
        super().__init__(WaterLog)

    def log_water(self, user_id: int, amount_ml: int, log_date=None) -> WaterLog:
        entry = WaterLog(user_id=user_id, amount_ml=amount_ml, log_date=log_date or date.today())
        db.session.add(entry)
        self.commit()
        return entry

    def get_water_logs_for_date(self, user_id: int, target_date=None):
        return (
            WaterLog.query.filter_by(user_id=user_id, log_date=target_date or date.today())
            .order_by(WaterLog.recorded_at.desc())
            .all()
        )

    def get_water_log_for_user(self, log_id: int, user_id: int):
        log = db.session.get(WaterLog, log_id)
        if log and log.user_id == user_id:
            return log
        return None

    def delete_water_log(self, log: WaterLog) -> None:
        db.session.delete(log)
        self.commit()

    def log_measurement(self, user_id: int, waist_cm, chest_cm, arms_cm, hips_cm) -> BodyMeasurement:
        m = BodyMeasurement(
            user_id=user_id,
            waist_cm=waist_cm,
            chest_cm=chest_cm,
            arms_cm=arms_cm,
            hips_cm=hips_cm,
        )
        db.session.add(m)
        self.commit()
        return m

    def list_measurements(self, user_id: int):
        return (
            BodyMeasurement.query.filter_by(user_id=user_id)
            .order_by(BodyMeasurement.recorded_at.desc())
            .all()
        )

    def get_measurement_for_user(self, meas_id: int, user_id: int):
        m = db.session.get(BodyMeasurement, meas_id)
        if m and m.user_id == user_id:
            return m
        return None

    def delete_measurement(self, m: BodyMeasurement) -> None:
        db.session.delete(m)
        self.commit()
