import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    analyst = "analyst"
    viewer = "viewer"


class JobStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


class TrendWindow(str, enum.Enum):
    seven_days = "7d"
    thirty_days = "30d"
    ninety_days = "90d"

