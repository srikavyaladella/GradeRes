import os

class Config:
    # Base directory of the project
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    # Uploads folder (for user resume files)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, '..', 'uploads')

    # Folder to store analyzed results
    ANALYSIS_FOLDER = os.path.join(BASE_DIR, '..', 'analysis')

    # Allowed file extensions
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

    # Secret key (for session / Flask security)
    SECRET_KEY = 'supersecretkey'  # Change this for production

    # Debug mode
    DEBUG = True  # Set to False in production
