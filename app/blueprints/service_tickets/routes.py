from .schemas import service_ticket_schema, service_tickets_schema
from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select
from app.models import Mechanic, ServiceTicket, Inventory, db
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


#=======Update mechanics on a service ticket=================
@service_tickets_bp.route("/<int:ticket_id>/edit", methods=["PUT"])
def update_ticket_mechanics(ticket_id):
    data = request.get_json() or {}

    remove_ids = data.get("remove_ids", [])
    add_ids = data.get("add_ids", [])

    service_ticket = db.session.get(ServiceTicket, ticket_id)
    if not service_ticket:
        return jsonify({"error": "Service Ticket not found."}), 404

    # --- Remove mechanics ---
    for mech_id in remove_ids:
        mechanic = db.session.get(Mechanic, mech_id)
        if not mechanic:
            return jsonify({"error": f"Mechanic with id {mech_id} not found."}), 404
        if mechanic in service_ticket.mechanics:
            service_ticket.mechanics.remove(mechanic)

    # --- Add mechanics ---
    for mech_id in add_ids:
        mechanic = db.session.get(Mechanic, mech_id)
        if not mechanic:
            return jsonify({"error": f"Mechanic with id {mech_id} not found."}), 404
        if mechanic not in service_ticket.mechanics:
            service_ticket.mechanics.append(mechanic)

    db.session.commit()

    return service_ticket_schema.jsonify(service_ticket), 200

# Adds a single part to an existing Service Ticket
@service_tickets_bp.route("/<int:ticket_id>/add_part/<int:part_id>", methods=['POST'])
def add_part_to_ticket(ticket_id, part_id):
    service_ticket = db.session.get(ServiceTicket, ticket_id)
    if not service_ticket:
        return jsonify({"error": "Service Ticket not found."}), 404

    part = db.session.get(Inventory, part_id)
    if not part:
        return jsonify({"error": "Inventory part not found."}), 404

    if part not in service_ticket.parts:
        service_ticket.parts.append(part)
        db.session.commit()
        return service_ticket_schema.jsonify(service_ticket), 200
    else:
        return jsonify({"error": "Part is already assigned to this Service Ticket."}), 400