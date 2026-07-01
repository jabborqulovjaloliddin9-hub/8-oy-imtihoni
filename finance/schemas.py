from drf_yasg.inspectors import SwaggerAutoSchema

class CustomSwaggerAutoSchema(SwaggerAutoSchema):
    def get_operation_id(self, operation_keys=None):
        operation_id = super().get_operation_id(operation_keys)
        if not operation_id:
            return operation_id
        return operation_id.replace('-', '_')
