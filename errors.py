#! RLabs Errors and Warnings
import sys, json, traceback, logging, six
from django.forms import ValidationError
from django.http import HttpResponse, HttpResponseBadRequest

from . import apisettings as gapicodes
from .helpers.utils.errors import OperationError, AuthError, ConfigurationError, \
	ConnectionError, ParseError

logger = logging.getLogger(__name__)


# Error Classes

class GuruValidationError(ValidationError):
	'''	Subclass of django.forms.ValidationError which allows for additional
		parameters to be added to added to a validation error
	'''

	def __init__(self, *args, **kwargs):
		self.details = kwargs.pop('details', {})
		super(GuruValidationError, self).__init__(*args, **kwargs)


class ApiPaginationError(OperationError):
	''' Error occurred while attempting to create paginated results
	'''
	pass


class GuruFormError(OperationError):
	'''	Unable to validate form (used by form validation helpers)
	'''
	pass


# Helper Methods

def error_report(err, err_traceback=None, include_message=False):
	''' Create an error report from an OperationError object and traceback string
		
		@input err (OperationError instance) : operation error instance which should
			be used to create the error report
		@input err_traceback (string) : A string containing a traceback that should 
			be added to the error report
		@input include_message (default=False) : Add the error message to the report
			in addition to the error user message, details, and traceback

		@returns : String which contains any user messages, details, traeback, and 
			(optionally) the error message
	'''
	edetails = (err.user_message, err.details, err_traceback)
	if hasattr(err, 'message'):
		if include_message: edetails = (err.message, ) + edetails
		return '\n'.join([str(s) for s in edetails if s is not None])
	else:
		if include_message: edetails = (six.u(err), ) + edetails
		return '\n'.join([str(s) for s in edetails if s is not None])


def operation_error(err, response, err_traceback=None):
    ''' Return JSON encoded error message to user

    	@input err (OperationError instance): operation error instance which
    		which should be used as the basis of the user error reoprt
    	@input response (dictionary): Dictionary object which will be
    		serialized to JSON 
    	@input err_traceback (default=None): An optional string containing a traceback
    		that can be added to the error report.
    '''
    # Log error and user message
    logger.error(error_report(err, err_traceback, include_message=True))
    # Send API fail code to client
    response[gapicodes.API_STATUS] = gapicodes.API_FAIL
    # Append error details
    if err.error_code: response[gapicodes.API_ERROR] = err.error_code
    if err.user_message: response[gapicodes.API_MESSAGE] = err.user_message
    # Return a specific status code to user
    if err.http_code:
        return HttpResponse(content=json.dumps(response), status=err.http_code)
    # Generic bad request response code
    return HttpResponseBadRequest(json.dumps(response))


def reraise_exception(err, errmsg):
	'''	Re-raise an existing error with a new error message

		@input err (Exception instance)
		@input errmsg (str): New error message to be attached to the exception instance
	'''
	# Insert the new error message
	if not getattr(err, 'args', None):
		err.args = ('',)
	err.args = (errmsg,)+err.args[1:]
	raise err