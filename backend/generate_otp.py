#!/usr/bin/python3
import secrets
import string
import os

# Configurable OTP file path (readable only by the local running user)
OTP_FILE = os.environ.get("RIVERLINK_OTP_FILE", "/tmp/.riverlink_otp")

def generate_otp(length=15):
    """
    Generates a cryptographically secure, random 15-character one-time password (OTP)
    and writes it to a hidden system file with strict permissions (0o600).
    """
    # Characters: letters and digits
    alphabet = string.ascii_letters + string.digits
    otp = ''.join(secrets.choice(alphabet) for _ in range(length))
    
    # Save the OTP to a hidden file readable only by the owner
    with open(OTP_FILE, "w") as f:
        f.write(otp)
    
    # Restrict permissions: read/write by owner only
    try:
        os.chmod(OTP_FILE, 0o600)
    except OSError:
        pass  # Gracefully handle OS limitations in non-Unix environments
    
    return otp

if __name__ == "__main__":
    print(f"Your RiverLink Admin OTP: {generate_otp()}")
