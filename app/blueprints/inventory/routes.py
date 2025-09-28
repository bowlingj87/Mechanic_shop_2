from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select
from app.models import Inventory, db
from .import inventory_bp
from .schemas import inventory_schema, inventories_schema

# ======= Create a new inventory part =======
@inventory_bp.route("/", methods=['POST'])
def create_inventory():
    try:
        new_part = inventory_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    # Check for existing part by name
    existing_part = db.session.execute(
        select(Inventory).where(Inventory.name == new_part.name)
    ).scalar_one_or_none()

    if existing_part:
        return jsonify({"error": "Part name already exists"}), 400

    db.session.add(new_part)
    db.session.commit()
    return jsonify(inventory_schema.dump(new_part)), 201

# ======= Retrieve all parts =======
@inventory_bp.route("/", methods=['GET'])
def get_inventory():
    parts = db.session.execute(select(Inventory)).scalars().all()
    return jsonify(inventories_schema.dump(parts)), 200

# ======= Retrieve a specific part by ID =======
@inventory_bp.route("/<int:part_id>", methods=['GET'])
def get_inventory_part(part_id):
    part = db.session.get(Inventory, part_id)
    if not part:
        return jsonify({"error": "Part not found."}), 404
    return jsonify(inventory_schema.dump(part)), 200

# ======= Update a part by ID =======
@inventory_bp.route("/<int:part_id>", methods=['PUT'])
def update_inventory(part_id):
    part = db.session.get(Inventory, part_id)
    if not part:
        return jsonify({"error": "Part not found."}), 404

    try:
        updated_data = inventory_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    for key, value in updated_data.__dict__.items():
        if key != "_sa_instance_state":
            setattr(part, key, value)

    db.session.commit()
    return jsonify(inventory_schema.dump(part)), 200

# ======= Delete a part by ID =======
@inventory_bp.route("/<int:part_id>", methods=['DELETE'])
def delete_inventory(part_id):
    part = db.session.get(Inventory, part_id)
    if not part:
        return jsonify({"error": "Part not found."}), 404

    db.session.delete(part)
    db.session.commit()
    return jsonify({"message": f"Inventory part id: {part_id} successfully deleted."}), 200

@inventory_bp.route("/test", methods=['GET'])
def test_route():
    return "Inventory blueprint is working!"