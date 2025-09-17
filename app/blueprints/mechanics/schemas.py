from app.extensions import ma
from app.models import Mechanic

class MechanicSchema(ma.SQLAlchemyAutoSchema):
        class Meta:
            model = Mechanic

mechanic_schema = MechanicSchema() #Serialize a single mechanic object
mechanics_schema = MechanicSchema(many=True)  #Serialize list of mechanics objects