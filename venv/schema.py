@"
from marshmallow import Schema, fields, validates, ValidationError
from datetime import datetime

class JobSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    company = fields.Str(required=True)
    location = fields.Str(required=True)
    posting_date = fields.DateTime(missing=lambda: datetime.utcnow())
    job_type = fields.Str(required=True)
    tags = fields.List(fields.Str(), required=False)

    @validates('title')
    def validate_title(self, value):
        if not value.strip():
            raise ValidationError('Title must not be empty')

    @validates('company')
    def validate_company(self, value):
        if not value.strip():
            raise ValidationError('Company must not be empty')

    @validates('location')
    def validate_location(self, value):
        if not value.strip():
            raise ValidationError('Location must not be empty')
"@ > schemas.py
