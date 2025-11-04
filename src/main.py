# src/main.py
import sys
import os
from loguru import logger
from config.settings import settings

# إضافة مسار النظام إلى sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.git_integration.repository_manager import RepositoryManager
from src.analysis.threat_model import ThreatModel
from src.analysis.vulnerability import VulnerabilityDetector
from src.validation.sandbox import SandboxManager
from src.intelligence.vuln_intelligence import vuln_intel

# إعداد اللوغو
logger.remove()
logger.add(sys.stderr, level=settings.log_level)

def main():
    """
    نقطة انطلاق التشغيل الرئيسي.
    """
    logger.info("=== بدء نظام كشف الثغرات الأمنية ===")
    
    # يمكنك تغيير هذا الرابط لاختيار أي مستودع تريد تحليله
    target_repo_url = "git@github.com:simon-ami/win-cli-mcp-server.git"
    
    repo_manager = RepositoryManager()
    threat_model_generator = ThreatModel()
    vulnerability_detector = VulnerabilityDetector()
    sandbox_manager = SandboxManager()
    
    repo_path = repo_manager.clone_or_pull(target_repo_url)
    if not repo_path:
        logger.error("لا يمكن المتابعة بدون المستودع.")
        return

    logger.info("--- إنشاء نموذج التهديد ---")
    threat_model_data = threat_model_generator.generate(repo_path)
    logger.info(threat_model_data)
    logger.info("-----------------------")

    logger.info("بدء فحص الثغرات الأمنية...")
    
    vulnerabilities = vulnerability_detector.scan(repo_path, threat_model_data)
    
    if not vulnerabilities:
        logger.info("لم يتم العثور على أي ثغرات أمنية في هذا المسح.")
    else:
        logger.info(f"تم العثور على {len(vulnerabilities)} ثغرة محتملة.")
        for i, vuln in enumerate(vulnerabilities):
            logger.info(f"\n--- تقرير #{i+1} ---")
            logger.info(f"الملف: {vuln['file_path']}")
            logger.info("التفاصيل:")
            logger.info(vuln['findings'])
            logger.info("---------------------\n")
    
    logger.info("=== انتهت عملية التحليل ===")

if __name__ == "__main__":
    main()
