# src/git_integration/repository_manager.py
import os
import git
from loguru import logger
from config.settings import settings

class RepositoryManager:
    """
    Manages Git repositories: cloning, pulling, and getting info.
    """
    def __init__(self):
        self.storage_path = settings.repo_storage_path
        os.makedirs(self.storage_path, exist_ok=True)

    def clone_or_pull(self, repo_url: str) -> str:
        """
        Clones the repository if it doesn't exist, or pulls latest updates if it does.
        """
        repo_name = repo_url.split('/')[-1].replace('.git', '')
        local_path = os.path.join(self.storage_path, repo_name)

        if os.path.exists(local_path):
            logger.info(f"Repository '{repo_name}' already exists. Pulling latest updates...")
            try:
                repo = git.Repo(local_path)
                origin = repo.remotes.origin
                origin.pull()
                logger.info("Successfully pulled updates.")
            except Exception as e:
                logger.error(f"Failed to pull updates: {e}")
        else:
            logger.info(f"Cloning repository '{repo_name}'...")
            try:
                git.Repo.clone_from(repo_url, local_path)
                logger.info("Successfully cloned repository.")
            except Exception as e:
                logger.error(f"Failed to clone repository: {e}")
                return None
        
        return local_path

    def get_latest_commit_hash(self, repo_path: str) -> str:
        """Returns the hash of the latest commit."""
        try:
            repo = git.Repo(repo_path)
            return repo.head.commit.hexsha
        except Exception as e:
            logger.error(f"Could not get latest commit: {e}")
            return None