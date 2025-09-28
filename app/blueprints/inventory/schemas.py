from app.extensions import ma
from app.models import Inventory

class InventorySchema(ma.SQLAlchemyAutoSchema):
        class Meta:
            model = Inventory
            load_instance = True
           
inventory_schema = InventorySchema() #Serialize a single mechanic object
inventories_schema = InventorySchema(many=True)  #Serialize list of mechanics objects