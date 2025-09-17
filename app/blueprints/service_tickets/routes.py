from .schemas import service_ticket_schema, service_tickets_schema
from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select
from app.models import Mechanic, ServiceTicket, db
from .import service_tickets_bp
from app.blueprints.service_tickets import service_tickets_bp



#=======Service Ticket Routes=================
# Create a new service ticket
@service_tickets_bp.route("/", methods= ['POST'])
def create_service_ticket():  
    try: 
        service_ticket_data = service_ticket_schema.load(request.json)
    except ValidationError as e:
         return jsonify(e.messages), 400
    
    new_service_ticket = ServiceTicket(**service_ticket_data)
    db.session.add(new_service_ticket)
    db.session.commit()
    return service_ticket_schema.jsonify(new_service_ticket), 201
# Retrive all Service Tickets
@service_tickets_bp.route("/", methods= ['GET'])
def get_service_tickets():
        query = select(ServiceTicket)
        service_tickets = db.session.execute(query).scalars().all()
        return service_tickets_schema.jsonify(service_tickets)

#Adds a relationship between a service ticket and the mechanics
@service_tickets_bp.route("/<int:ticket_id>/assign_mechanic/<int:mechanic_id>", methods=['PUT'])
def assign_mechanic_to_ticket(ticket_id, mechanic_id):
    service_ticket = db.session.get(ServiceTicket, ticket_id)

    if not service_ticket:
        return jsonify({"error": "Service Ticket not found."}), 404

    mechanic = db.session.get(Mechanic, mechanic_id)

    if not mechanic:
        return jsonify({"error": "Mechanic not found."}), 404

    service_ticket.mechanics.append(mechanic)
    db.session.commit()

    return service_ticket_schema.jsonify(service_ticket), 200

# Removes a relationship between a service ticket and the mechanics
@service_tickets_bp.route("/<int:ticket_id>/remove_mechanic/<int:mechanic_id>", methods=['PUT'])
def remove_mechanic_from_ticket(ticket_id, mechanic_id):
     service_ticket = db.session.get(ServiceTicket, ticket_id)
     
     if not service_ticket:
          return jsonify({"error": "Service Ticket not found."}), 404
     
     mechanic = db.session.get(Mechanic, mechanic_id)
     
     if not mechanic:
          return jsonify({"error": "Mechanic not found."}), 404
     
     if mechanic in service_ticket.mechanics:
          service_ticket.mechanics.remove(mechanic)
          db.session.commit()
          return service_ticket_schema.jsonify(service_ticket), 200
     else:
          return jsonify({"error": "Mechanic is not assigned to this Service Ticket."}), 400
     