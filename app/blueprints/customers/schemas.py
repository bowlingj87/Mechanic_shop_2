from app.extensions import ma
from app.models import Customer

# Schema for serializing and deserializing objects
class CustomerSchema(ma.SQLAlchemyAutoSchema):
     class Meta:
          model = Customer

customer_schema = CustomerSchema() #Serialize a single customer object
customers_schema = CustomerSchema(many=True)  #Serialize list of customers objects
login_schema = CustomerSchema(exclude=['name','phone']) #Schema for login, exclude non-essential fields