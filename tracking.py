from repositories.repository_factory import RepositoryFactory


def log_activity(project_id, user_id, action, details=""):
    return RepositoryFactory.get_repository("activity").add(project_id, user_id, action, details)


def notify(user_id, message):
    return RepositoryFactory.get_repository("notification").add(user_id, message)
