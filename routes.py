from flask import Blueprint, request, jsonify
from models import db, Tenant, User, UserTenantRole
from auth import verify_password, generate_token, token_required
import bcrypt
from datetime import datetime


routes = Blueprint('routes', __name__)

@routes.route('/tenant/signup', methods=['POST'])
def tenant_signup():
    data = request.json
    tenant = Tenant(
        organization_name=data['organization_name'],
        organization_type=data['organization_type'],
        contact_email=data['contact_email']
    )
    db.session.add(tenant)
    db.session.commit()
    return jsonify({'message': 'Tenant created', 'tenant_id': tenant.id}), 201

@routes.route('/user/signup', methods=['POST'])
def user_signup():
    data = request.json
    tenant_id = data['tenant_id']
    email = data['email']
    if User.query.filter_by(tenant_id=tenant_id, email=email).first():
        return jsonify({'message': 'User already exists in this tenant'}), 400

    hashed_pw = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
    user = User(
        tenant_id=tenant_id,
        email=email,
        hashed_password=hashed_pw.decode('utf-8'),
        full_name=data['full_name']
    )
    db.session.add(user)
    db.session.commit()

    # Optional: Add default role
    role = UserTenantRole(
        user_id=user.id,
        tenant_id=tenant_id,
        role=data.get('role', 'user'),
        created_by=data.get('created_by', None)
    )
    db.session.add(role)
    db.session.commit()

    return jsonify({'message': 'User registered', 'user_id': user.id}), 201

@routes.route('/user/login', methods=['POST'])
def login_user():
    data = request.json
    user = User.query.filter_by(tenant_id=data['tenant_id'], email=data['email']).first()

    if not user or not verify_password(user.hashed_password, data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401

    # Update last login
    user.last_login = datetime.now()
    db.session.commit()

    # Retrieve user role (if any)
    role_obj = UserTenantRole.query.filter_by(
        user_id=user.id,
        tenant_id=user.tenant_id,
        is_active=True
    ).first()
    role = role_obj.role if role_obj else 'user'

    # Generate token
    token = generate_token(user.id, user.tenant_id, role)

    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user_id': user.id,
        'role': role,
    }), 200


@routes.route('/protected', methods=['GET'])
@token_required
def protected_route():
    return jsonify({'message': f"Welcome user {request.user['user_id']} with role {request.user['role']}!"})


# Get all tenants
@routes.route('/tenants', methods=['GET'])
def get_all_tenants():
    tenants = Tenant.query.all()
    return jsonify([
        {
            'tenant_id': tenant.id,
            'organization_name': tenant.organization_name,
            'organization_type': tenant.organization_type,
            'contact_email': tenant.contact_email,
            'is_active': tenant.is_active,
            'created_at': tenant.created_at,
            "onboard_at": tenant.onboard_at
        }
        for tenant in tenants
    ]), 200

# Get all users under a specific tenant
@routes.route('/tenants/<tenant_id>/users', methods=['GET'])
def get_users_by_tenant(tenant_id):
    users = User.query.filter_by(tenant_id=tenant_id).all()
    return jsonify([
        {
            'user_id': user.id,
            'email': user.email,
            'full_name': user.full_name,
            'is_active': user.is_active,
            'email_verified': user.email_verified,
            'created_at': user.created_at,
            'hashed_password': user.hashed_password,
            'last_login' : user.last_login,
            'tenant_id': user.tenant_id
        }
        for user in users
    ]), 200