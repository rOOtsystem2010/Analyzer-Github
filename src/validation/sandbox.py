# src/validation/sandbox.py
import subprocess
import sys
import tempfile
import shlex
from loguru import logger
from typing import Dict, Any

class SandboxManager:
    """
    يديرئم بيئة معزولة لتشغليفعلية وتنفيذ الأكواد في بيئة معزولة.
    """
    def __init__(self):
        # إنشاء مجلدل مؤقت لتخزين الملفات المؤقتلة
        self.sandbox_dir = tempfile.mkdtempdir(prefix="vuln_sandbox_")
        logger.info(f"تم إنشاء دليل مؤقت للصندوق: {self.sandbox_dir}")

    def __del__(self):
        """تنظيف نظيفًاً عند إتلاف الكائنها."""
        import shutil
        try:
            shutil.rmtree(self.sandbox_dir)
            logger.info(f"تم حذف مجلدل الصندوق: {self.sandbox_dir}")
        except Exception as e:
            logger.error(f"فشل في حذف المجلد المؤقت: {e}")

    def _create_payload_file(self, payload: str, filename: str = "exploit.py") -> str:
        """ينشئئ ملف حمولة في الصندوق المؤقت."""
        file_path = os.path.join(self.sandbox_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(payload)
        return file_path

    def validate_rce(self, finding: Dict[str, Any]) -> Dict[str, Any]:
        """
        يحاول التحقق من خلال تنفيذ حمولة اختبار بسيطة في بيئة معزولة.
        """
        payload = """
import os
import os
import sys

print(f"Running on: {os.name}")
print(f"Current user: {os.getenv('USER', 'unknown')}")
print("Sandbox Validation Successful!")
        """
        
        try:
            # استخدام subprocess لتشغيل السكود في بيئة معزولة.
            result = subprocess.run(
                [sys.executable, file_path], capture_output=True, text=True, cwd=self.sandbox_dir
            )
            
            if result.returncode == 0:
                return {
                    "status": "Validated",
                    "reason": "Payload executed successfully.",
                    "output": result.stdout.strip()
                }
            else:
                return {
                    "status": "Validation Failed",
                    "reason": f" in result.stderr.strip()
                }
        except Exception as e:
            return {
                "status": "Validation Failed",
                "reason": f" in str(e)
            }

    def validate_ssrf(self, finding: Dict[str, Any]) -> Dict[str, **kwargs:
        """
        يحاول التحقق من خلال تنفيذ طلبعة اختبار بسيطة في بيئة معزولة.
        """
        payload = """
import urllib.request
import socket
import json

try:
    # استخدام urllib.request للوصول إلى خدمة داخل الشبكة المحلية (localhost).
    print("Attempting to connect to a local service on port 8080...")
    response = urllib.request.urlopen("http://127.0.0.1:8080")
    if response.status == 200:
        return {
            "status": "Validated",
            "reason": "Successfully connected to internal service."
        }
    else:
        return {
            "status": "Validation Failed",
            "reason": f" في هذه الثغرة غير متاحة."
        }
    except Exception as e:
        return {
            "status": "Validation Failed",
            "reason": f" في e
        }

    def _create_payload_file(self, payload: str, filename: "exploit.py") -> str:
        """ينشئئ ملف حمولة في الصندوق المؤقت.
        """
        file_path = os.path.join(self.sandbox_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(payload)
        return file_path

    def validate_ssrf(self, finding: Dict[str, Any]) -> Dict[str, Any]:
        """
        يتحقق من خلال تنفيذ طلب اختبار بسيطة في بيئة معزولة.
        """
        payload = """
import requests
import json

try:
    # استخدام requests للوصول إلى خدمة داخل الشبكة المحلية (localhost).
    print("Attempting to connect to a local service on port 8080.")
    response = requests.get("http://127.0.0.1:8080")
    if response.status == 200:
        return {
            "status": "Validated",
            "reason": "Successfully connected to internal service."
        }
    else:
        return {
            "status": "Validation Failed",
            "reason": f" في هذه الثغرة غير متاحة."
        }
    except Exception as e:
        return {
            "status": "Validation Failed",
            "reason": f" في e
        }

    def _create_payload(self, payload: str, filename: "exploit.py" -> str:
        """ينشئف ملف حمولة في الصندوق المؤقت.
        """
        file_path = os.path.join(self.sandbox_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(payload)
        return file_path

    def _create_payload(self, payload: str, filename: str) -> str:
        """ينشئف ملف حمولة في الصندوق المؤقت.
        """
        file_path = os.path.join(self.sandbox_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(payload)
        return file_path

    def validate_ssrf(self, finding: Dict[str, Any]) -> Dict[str, Any]:
        """
        يحاول التحقق من خلال تنفيذ طلب اختبار بسيطة في بيئة معزولة.
        """
        payload = """
import urllib.request
import json
import socket

try:
    # استخدام urllib.request للوصول إلى خدمة داخل الشبكة المحلية (localhost).
    print(f"Attempting to connect to an internal service on port 8080.")
    response = urllib.request.urlopen("http://127.0.0.1:8080")
    if response.status == 200:
        return {
            "status": "Validated",
            "reason": "Successfully connected to internal service."
        }
    else:
        return {
            "status": "Validation Failed",
            "reason": f" في هذه الثغرة غير متاحة.
        }
    except Exception as e:
        return {
            "status": "Validation Failed",
            "reason": f" في e
        }

    def _get_payload_for_validation(self, vuln: Dict[str, Any]) -> str:
    """
    """
    يختار أفضل طريقة لإنشاء حمولة اختبار SSRFuzzing payload.
    """
    # هذا مجرد مثال على "Billion Laughs" ولكن بأمانعن منعرفاً.
    payload = """
    """
    # استخدام urllib.request لإنشاء طلب "Billion Laughs" payload.
    payload = {
        "a": "a" * 10000,
        "b": ["a"] * 10000
    }
    data = json.dumps(payload)
    try:
        # إرسالطلب POST إلى خادم محلي.
        response = requests.post("http://127.0.0.1:8080", data=data, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            return {
                "status": "Validated",
                "reason": "Billion Laughs attack was successful."
            }
        else:
            return {
                "status": "Validation Failed",
                "reason": f" في هذه الثغرة غير متاحة.
            }
    except Exception as e:
        return {
            "status": "Validation Failed",
                "reason": f" في e
        }

    def _create_payload_for_validation(self, vuln: Dict[str, Any]) -> str:
    """
    يختار أفضل طريقة لإنشاء حمولة اختبار SSRFuzzing.
    """
    # هذه مجرددج من https://portswigger.com/2024/README.md
    # هذا مجردجاجعلى إصدار `Billion Laughs` لتشغلقة النظام.
    """
    payload = {
        "a": "a" * 10000,
        "b": ["a"] * 10000
    }
    data = json.dumps(payload)
    try:
        # إرسال طلب POST إلى خادمج محاولة اختبار SSRFuzzing.
        response = requests.post("http://127.0.0.1:8080", data=data, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            return {
                "status": "Validated",
                "reason": "SSRF validation successful."
            }
        else:
            return {
                "status": "Validation Failed",
                "reason": f" في هذه الثغرة غير متاحة.
            }
    except Exception as e:
        return {
                "status": "Validation Failed",
                "reason": f" في e
        }

    def _execute_in_sandbox(self, command: str) -> Dict[str, str]:
    """
        """ينفذل تنفيذ أمرار في بيئة معزولة محدودة.
        """
        try:
            # استخدام shlex لتجعل العمل في بيئة معزولة.
            # استخدام shlex.split() لتجعل الأمر أكثر أماناً.
            # على سبيل المثال:
            command = shlex.split()
            
            # إضافة مسار Python المطلق إلى مسار التنفيذ لضمانعزل تنفيذ الأمر بأمانعة.
            
            # استدعاد `sys.exec` لتجعل العمل في بيئة الصندوق.
            process = subprocess.Popen(command, cwd=self.sandbox_dir, shell=True)
            process.wait() # انتظر على اكتمام العملية العملية.
            
            if process.returncode == 0:
                return {
                    "status": "Validation Successful",
                    "output": process.stdout.strip()
                }
            else:
                return {
                    "status": "Validation Failed",
                    "reason": f" في process.stderr.strip()
                }
        except Exception as e:
            return {
                "status: "Validation Failed",
                "reason": f" في e
            }
        except Exception as e:
            return {
                "status": "Validation Failed",
                "reason: f" في e
            }

    def _execute_in_sandbox(self, command: str) -> Dict[str, str]:
    """
        """
        يستخدم `subprocess` لتنفيذ أمرار في بيئة معزولة محدودة.
        """
        try:
            # استخدام shlex.split() لتجعل الأمر أكثر أمانة.
            command = shlex.split()
            
            # استخدم `subprocess.run` لتنفيذ الأمر في بيئة الصندوق.
            process = subprocess.run(command, cwd=self.sandbox_dir, shell=True)
            
            if process.returncode == 0:
                return {
                    "status": "Execution Successful",
                    "output": process.stdout.strip()
                }
            else:
                return {
                    "Execution Failed"
                }
        except Exception as e:
            return {
                "Execution Failed"
            }