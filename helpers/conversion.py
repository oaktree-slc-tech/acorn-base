import traceback, calendar, datetime, logging

from .. import apisettings as gapicodes
from ..errors import OperationError

from .base import gsetting

logger = logging.getLogger(__name__)


def unixtimestamp(dateobj): return calendar.timegm(dateobj.utctimetuple())


CONVERT2INT_EMSG = 'Unable to convert object to integer'


def request_queryparam2str(query_param, separator=','):
	'''	Converts a query parameter (which may be a list) to a single string value
	'''
	if isinstance(query_param, (list, tuple)):
		return separator.join(query_param)

	return query_param


def convert2int(value):
	''' Convert value to an integer
	'''
	# Convert value to integer
	if type(value) == int: pass
	else:
		try: value = int(value)
		except Exception as err:
			raise OperationError(CONVERT2INT_EMSG, error_code=gapicodes.API_OP_ERROR,
				user_message=CONVERT2INT_EMSG, http_code=409, 
				details='Error: %s\n\nTraceback: %r' % (str(err), traceback.format_exc()))
	
	# Verify conversion
	if type(value) != int:
		raise OperationError(CONVERT2INT_EMSG, error_code=gapicodes.API_OP_ERROR,
			user_message=CONVERT2INT_EMSG, http_code=409)

	return value


def datetime2str(dateobject, datetime_format=None):
	'''	Convert a datetime object to a string, uses the project DATETIME_FORMAT setting
		by default with a fallback to the ISO datetime string format specified in guru/apisettings
		if the DATETIME_FORMAT global is not defined in the Django settings module.
		@input dateboject (datetime.datetime): Datetime object to be converted to string
	'''
	# Date/time format
	if not datetime_format:
		datetime_format = gsetting('DATESTRING_FORMAT', None) if gsetting('DATETIME_FORMAT', None) \
			else gapicodes.DATESTRING_FORMAT
	if isinstance(dateobject, (datetime.datetime, datetime.date)):
		return dateobject.strftime(datetime_format)
	raise TypeError('Unable to convert dateboject to string, wrong type')


def str2datetime(datestr, datetime_format=None):
	'''	Convert a date/time string to a datetime object. Uses the project DATETIME_FORMAT setting
		by a default with a fallback to the ISO datetime string format specified in guru/apisettings
		if the DATETIME_FORMAT global is not defined in the Django settings module.

		@input datestr (str)
	'''
	# Date/time format
	if not datetime_format:
		datetime_format = gsetting('DATESTRING_FORMAT', gapicodes.DATESTRING_FORMAT)
	
	# Convert the object using the provided datetime
	try: return datetime.datetime.strptime(datestr, datetime_format)

	# Unable to convert with provided datetime, try other datetime formats
	except ValueError:
		datetime_formats = tuple(set(gapicodes.GURU_DATESTRING_FORMATS + (gsetting('DATETIME_FORMAT'),) \
			+ gsetting('DATETIME_INPUT_FORMATS', tuple())))

		# Attempt conversion via alternative formats
		for datetime_format in datetime_formats:
			try: return datetime.datetime.strptime(datestr, datetime_format)
			except ValueError as err: pass

		# Attempt conversion via dateutil.parser
		try: return dateutil.parser.parse(datestr)
		except ValueError as err: pass
		
		raise ValueError(('Unable to convert time data %s to datetime object via provided formats'
				+ ' or via dateutils.parser.parse. Formats: %s') % (datestr, ', '.join(datetime_formats)))


def str2date(datestr, datetime_format=None):
	'''	Convert a date string to a date object. For conversion to datetime objects use str2datetime.
	'''
	d = str2datetime(datestr, datetime_format)
	return datetime.date(d.year, d.month, d.day)