import secrets
from datetime import datetime, timedelta
from core.db_singleton import DatabaseConnection


class VerificationCode:
    """Model: a 6-digit email code used to confirm a password change (FR-4).
    A code expires after 10 minutes, works once, and allows 5 wrong attempts."""

    EXPIRY_MINUTES = 10
    MAX_ATTEMPTS = 5

    WRONG = "Wrong code"

    def __init__(self, id, user_id, code, expiry_time, is_used, attempts):
        self.id = id
        self.user_id = user_id
        self.code = code
        self.expiry_time = expiry_time
        self.is_used = bool(is_used)
        self.attempts = attempts

    @staticmethod
    def generate_code():
        """Six random digits, e.g. '042913' (secrets = safe randomness)."""
        return "%06d" % secrets.randbelow(1000000)

    def check(self, entered, now=None):
        """Return an error message, or None when the entered code is correct."""
        now = now or datetime.now()
        if self.is_used:
            return "This code was already used. Request a new one"
        if self.expiry_time < now:
            return "This code has expired. Request a new one"
        if self.attempts >= VerificationCode.MAX_ATTEMPTS:
            return "Too many wrong attempts. Request a new code"
        if (entered or "").strip() != self.code:
            return VerificationCode.WRONG
        return None

    @staticmethod
    def from_row(row):
        return VerificationCode(row["id"], row["user_id"], row["code"],
                                row["expiry_time"], row["is_used"], row["attempts"])

    @staticmethod
    def issue(user_id):
        """Cancel the user's older codes, save a new one and return its text."""
        db = DatabaseConnection()
        db.execute("UPDATE verification_codes SET is_used=1 WHERE user_id=%s AND is_used=0",
                   (user_id,))
        code = VerificationCode.generate_code()
        expiry = datetime.now() + timedelta(minutes=VerificationCode.EXPIRY_MINUTES)
        db.execute("INSERT INTO verification_codes (user_id, code, expiry_time, is_used, attempts) "
                   "VALUES (%s, %s, %s, 0, 0)", (user_id, code, expiry))
        return code

    @staticmethod
    def find_active(user_id):
        db = DatabaseConnection()
        row = db.fetch_one("SELECT id, user_id, code, expiry_time, is_used, attempts "
                           "FROM verification_codes WHERE user_id=%s AND is_used=0 "
                           "ORDER BY id DESC LIMIT 1", (user_id,))
        return VerificationCode.from_row(row) if row else None

    @staticmethod
    def verify(user_id, entered):
        """Check the code. Returns an error message, or None (and burns the code)."""
        record = VerificationCode.find_active(user_id)
        if record is None:
            return "No active code. Request a new one"
        error = record.check(entered)
        db = DatabaseConnection()
        if error == VerificationCode.WRONG:
            db.execute("UPDATE verification_codes SET attempts = attempts + 1 WHERE id=%s",
                       (record.id,))
        elif error is None:
            db.execute("UPDATE verification_codes SET is_used=1 WHERE id=%s", (record.id,))
        return error
