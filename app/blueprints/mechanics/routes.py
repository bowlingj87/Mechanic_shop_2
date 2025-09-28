from .schemas import mechanic_schema, mechanics_schema
from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select
from app.models import Mechanic, db
from .import mechanics_bp
from sqlalchemy import func
from app.models import ServiceTicket

#=======Mechanics Routes=================
# Create a new mechanic
@mechanics_bp.route("/", methods= ['POST'])
def create_mechanic():  
    try: 
        mechanic_data = mechanic_schema.load(request.json)
    except ValidationError as e:
         return jsonify(e.messages), 400
    
    query = select(Mechanic).where(Mechanic.email == mechanic_data['email'])
    existing_mechanic = db.session.execute(query).scalars().all()
    if existing_mechanic:
         return jsonify({"error": "Email already exists"}), 400
    
    new_mechanic = Mechanic(**mechanic_data)
    db.session.add(new_mechanic)
    db.session.commit()
    return mechanic_schema.jsonify(new_mechanic), 201

# Retrive all Mechanics
@mechanics_bp.route("/", methods= ['GET'])
def get_mechanics():
     query = select(Mechanic)
     mechanics = db.session.execute(query).scalars().all()
     return mechanics_schema.jsonify(mechanics)

# Retrive a specific Mechanic by ID
@mechanics_bp.route("/<int:mechanic_id>", methods=['GET'])
def get_mechanic(mechanic_id):
     mechanic = db.session.get(Mechanic, mechanic_id)

     if mechanic: 
          return mechanic_schema.jsonify(mechanic), 200
     return jsonify({"error": "Mechanic not found."}), 404
# Update a Mechanic by ID
@mechanics_bp.route("/<int:mechanic_id>", methods=['PUT']) 
def update_mechanic(mechanic_id):
     mechanic = db.session.get(Mechanic, mechanic_id)

     if not mechanic:
        return jsonify ({"error": "Mechanic not found."}), 404
     
     try:
          mechanic_data = mechanic_schema.load(request.json)
     except ValidationError as e:
          return jsonify(e.messages), 400
     
     for key, value in mechanic_data.items():
          setattr(mechanic, key, value)

          db.session.commit()
          return mechanic_schema.jsonify(mechanic), 200
     
        # Delete a Mechanic by ID
@mechanics_bp.route("/<int:mechanic_id>", methods=['DELETE'])
def delete_mechanic(mechanic_id):
    mechanic = db.session.get(Mechanic, mechanic_id)

    if not mechanic:
        return jsonify({"error": "Mechanic not found."}), 404
          
    db.session.delete(mechanic)
    db.session.commit()
    return jsonify({"message": f'Mechanic id: {mechanic_id}, successfully deleted.'}), 200

#=======Mechanics sorted by number of tickets=================
@mechanics_bp.route("/rankings", methods=["GET"])
def most_active_mechanics():
    # Count tickets per mechanic using outer join to include mechanics with 0 tickets
    mechanics_with_counts = (
        db.session.query(
            Mechanic,
            func.count(ServiceTicket.id).label("ticket_count")
        )
        .outerjoin(Mechanic.service_tickets)  # Make sure backref 'service_tickets' exists in Mechanic model
        .group_by(Mechanic.id)
        .order_by(func.count(ServiceTicket.id).desc())
        .all()
    )

    result = []
    for mechanic, count in mechanics_with_counts:
        result.append({
            "id": mechanic.id,
            "name": mechanic.name,
            "email": mechanic.email,
            "tickets_worked": count
        })

    return jsonify(result), 200