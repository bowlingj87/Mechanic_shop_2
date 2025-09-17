from app.extensions import ma
from app.models import ServiceTicket

#===========SCHEMAS================

class ServiceTicketSchema(ma.SQLAlchemyAutoSchema):
     class Meta:
          model = ServiceTicket
          include_fk = True

service_ticket_schema = ServiceTicketSchema() #Serialize a single service ticket object
service_tickets_schema = ServiceTicketSchema(many=True)  #Serialize list of service ticket