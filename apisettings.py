# Date Format
DATESTRING_FORMAT = '%Y-%m-%dT%H:%M:%SZ' 	# UTC ISO Date/Time Format
TOKEN_LENGTH = 16	# Default token length

# True/False - Enabled/Disabled Structures
ENABLED_DISABLED = ((True, 'Enabled'), (False, 'Disabled'))
DISABLED_ENABLED = ((False, 'Disabled'), (True, 'Enabled'))
TRUE_FALSE = ((True, 'True'), (False, 'False'))
NO_YES = ((False, 'No'), (True, 'Yes'))
YES_NO = ((True, 'Yes'), (False, 'No'))


# API - General Codes
API_STATUS = 'status'
API_MESSAGE = 'message'
API_ERROR = 'error'
API_ERRORS = 'errors'
API_ERROR_CODE = 'code'
API_MESSAGE_HEADER = 'header'
API_MESSAGE_SUBHEAD = 'subheader'
API_OPTION = 'value'

# API - Status Codes
API_OP = 'operation'
API_OPRESULT = 'operation-result'
API_OPS = 'operations'

API_INIT = 'initialized'
API_FAIL = 'fail'
API_SUCCESS = 'success'
API_PENDING = 'pending'
API_OP_CANCELED = 'canceled'
API_OP_RETRY = 'retry'

# API - Operation Codes
API_OBJECT_CREATE = 'object-create'
API_OBJECT_UPDATE = 'object-update'
API_OBJECT_DELETE = 'object-delete'
API_OBJECT_DATA = 'object-data'
API_OBJECT_TYPE = 'object-type'

# API - Error Codes
API_JSON_PARSE_ERROR = 'error-parse-JSON'
API_AUTH_ERROR = 'error-authorization'

# API - Update URL Codes
API_UPDATE_URL = 'href-update'
API_FILTER_URL = 'href-filter'


# API - Form Codes/Attributes
API_FORM_FIELD_MODEL_FIELDNAME = 'model-fieldname'


# API - Autocomplete Codes
API_AUTOCOMPLETE_RESULTS = 'results'
API_AUTOCOMPLETE_RESULT_VALUE = 'value'
API_AUTOCOMPLETE_RESULT_LABEL = 'label'
API_AUTOCOMPLETE_RESULT_DESCRIPTION = 'description'