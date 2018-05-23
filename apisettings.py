# Date String Formats
DATESTRING_MONTH_DAY = '%Y-%m-%d'
DATESTRING_MONTH_DAY_US = '%m/%d/%Y'

# Date/Time Strings FOrmats
DATESTRING_DAY_TIME = '%Y-%m-%dT%H:%M:%S'
DATESTRING_FORMAT = DATESTRING_DAY_TIME+'Z' 	# UTC ISO Date/Time Format
DATESTRING_FORMAT_MICRO = DATESTRING_DAY_TIME+'.%f'
DATESTRING_FORMAT_MICRO_Z = DATESTRING_FORMAT_MICRO+'Z'

# Timezone Formats
DATESTRING_FORMAT_TZ = DATESTRING_DAY_TIME+' %Z'
DATESTRING_FORMAT_MICRO_TZ = DATESTRING_FORMAT_MICRO+' %Z'
DATESTRING_FORMAT_SHORT_TZ = DATESTRING_DAY_TIME+'%Z'
DATESTRING_FORMAT_MICRO_SHORT_TZ = DATESTRING_FORMAT_MICRO+'%Z'

GURU_DATESTRING_MONTH_DAY_FORMATS = (DATESTRING_MONTH_DAY, DATESTRING_MONTH_DAY_US)

GURU_DATESTRING_FORMATS = ( DATESTRING_FORMAT,) \
	+ GURU_DATESTRING_MONTH_DAY_FORMATS \
	+ ( DATESTRING_FORMAT_MICRO_Z, DATESTRING_FORMAT_TZ, DATESTRING_FORMAT_MICRO_TZ, 
		DATESTRING_FORMAT_SHORT_TZ, DATESTRING_FORMAT_MICRO_SHORT_TZ )

FILE_IDENTIFIER_DATETIME_FORMAT = '%Y-%m%d'

# Default token length
TOKEN_LENGTH = 16       # Default token length 
LOGIN_TOKEN_LENGTH = 8	# Default login token length
LOGIN_TOKEN_CHARS = 'bcdfhjkmnqrstvwxyz25679'
ACCESS_ID_LENGTH = 8	# Default login token length
ACCESS_ID_CHARS = 'bcdfhjkmnqrstvwxyz25679'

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

API_TRACEBACK = 'traceback'

# API - Status Codes
API_OP = 'operation'
API_OPRESULT = 'operation-result'
API_OPS = 'operations'

API_INIT = 'initialized'			# Initialized
API_FAIL = 'fail'					# Completed State: Fail
API_SUCCESS = 'success'				# Completed State: Success
API_COMPLETE = 'complete'			# Completed State: Indeterminate State
API_PENDING = 'pending'	
API_OP_CANCELED = 'canceled'		# Completed State: Canceled
API_OP_RETRY = 'retry'				# Completed State: Retry

# Object Update Codes
API_UNDEFINE = 'undefine'				# Update property (deprecated). When true, object is removed and redefined.
API_UPDATE_INPLACE = 'update-inplace'	# Update property: attempt to modify properties without removing and redefining

# API - Operation Codes
API_CLIENT_ID = 'cid'
API_OBJECT_CREATE = 'object-create'
API_OBJECT_UPDATE = 'object-update'
API_OBJECT_DELETE = 'object-delete'
API_OBJECT_DATA_HEADER = 'X-Object-Data'
API_META_OBJECT_DATA_HEADER = 'HTTP_X_OBJECT_DATA'
API_OBJECT_DATA = 'object-data'
API_OBJECT_TYPE = 'object-type'


# General Error Codes
API_PARSE_ERROR = 'parse-error'

# API - Error Codes
API_JSON_PARSE_ERROR = 'error-parse-JSON'
API_AUTH_ERROR = 'error-authorization'
API_OP_ERROR = 'error-operation'


# API - Update URL Codes
API_CREATE_URL = 'href-create'
API_UPDATE_URL = 'href-update'
API_FILTER_URL = 'href-filter'
API_SEARCH_URL = 'href-search'
API_AUTH_URL = 'href-auth'


# API - Form Codes/Attributes
API_FORM_FIELD_MODEL_FIELDNAME = 'model-fieldname'


# API - Autocomplete Codes
API_AUTOCOMPLETE_RESULTS = 'results'
API_AUTOCOMPLETE_RESULT_VALUE = 'value'
API_AUTOCOMPLETE_RESULT_LABEL = 'label'
API_AUTOCOMPLETE_RESULT_DESCRIPTION = 'description'


# Application Logging
LOG_FORMAT = '%(levelname)s %(asctime)s: %(message)s'
APPLICATION_LOG_FORMAT = LOG_FORMAT


# Management Command Logging
MANAGEMENT_LOG_FORMAT = LOG_FORMAT
MANAGEMENT_LOG_LEVEL = 'INFO'


# API - Pagination Codes
API_PAGINATION_HEADER = 'X-Pagination'
API_PAGINATION_PAGE = 'page'
API_PAGINATION_ITEMS = 'items'
API_PAGINATION_PAGE_NUM_RESULTS = 'page-num-results'
API_PAGINATION_PAGE_FIRST = 'page-first'
API_PAGINATION_PAGE_LAST = 'page-last'
API_PAGINATION_PAGE_PREVIOUS = 'page-previous'
API_PAGINATION_PAGE_NEXT = 'page-next'
API_PAGINATION_RESULT_RANGE_START = 'result-range-start'
API_PAGINATION_RESULT_RANGE_STOP = 'result-range-stop'
API_PAGINATION_RESULT_TOTAL = 'result-total'

API_PAGINATION_PAGE_DEFAULT = 1
API_PAGINATION_ITEMS_DEFAULT = 10

# API - Pagination Errors
API_PAGINATION_ERROR_OUT_OF_BOUNDS = 'result-out-of-bounds'
API_PAGINATION_ERROR_TRANSFORM_FUNCTION = 'invalid-json-transform'


# Status Codes
API_STATUS_CODE = 'status-code'
STATUS_400 = 400
STATUS_404 = 404
STATUS_401 = 401
STATUS_403 = 403

API_SERVER_RESPONSE = 'server-response'
API_SERVER_URL = 'href'


# Remote Request Settings
VERIFY_SSL_CONNECTIONS = True
HTTP_REQUEST_TIMEOUT_DEFAULT = 10


# Connection Schemes
HTTP = 'http'
HTTPS = 'https'

HTTP_CONTENT_TYPE_HEADER = 'Content-Type'
HTTP_CONTENT_DISPOSITION_HEADER = 'Content-Disposition'
HTTP_CONTENT_TYPE_JSON = 'application/json'
HTTP_CONTENT_TYPE_CSV = 'text/csv'

HTTP_CONTENT_ATTACHMENT_TEMPLATE = 'attachment; filename=%s'


# HTTP Request Verbs
HTTP_GET = 'GET'
HTTP_PUT = 'PUT'
HTTP_POST = 'POST'
HTTP_DELETE = 'DELETE'
HTTP_OPTIONS = 'OPTIONS'