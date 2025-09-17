from flask_marshmallow import Marshmallow
from flask_sqlalchemy import SQLAlchemy

# Instantiate your SQLAlchemy database
db = SQLAlchemy()
ma = Marshmallow()