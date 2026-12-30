# INTENTIONALLY VULNERABLE TEST FIXTURE — do not deploy. Values are fake.
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://app_admin:Wq7Lp2Zr9Tx4@prod-db.internal:5432/app")  # V01
JWT_SECRET = "n4Vb8Kq2Mz6Xr1Ts"                                                                        # V02
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
CRM_API_KEY = os.environ.get("CRM_API_KEY")
DEBUG = True                                                                                         # V03
