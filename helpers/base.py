import logging

from django.conf import settings

from ..errors import OperationError, AuthError, ConfigurationError, \
	ConnectionError, ParseError, operation_error
from .. import apisettings as gapicodes
from .. import auth as guru_auth

logger = logging.getLogger(__name__)


def gsetting(name, default=None): return getattr(settings, name, default)


def gextend(destination, *sources):
	'''	Create a copy of the destination, and copy the keys/values in the source objects
		to the destination.
	'''
	dcopy = destination.copy()
	for s in sources: dcopy.update(s)
	return dcopy


def assignproperty(gobject, propname, propval):
	'''	Assign the property name to the property value if the property value is a non-null value
		@input gobject (object): Object to which the property should be assigned
		@input propname (str): Property name
		@input property value: Property value
	'''
	if propval is not None: setattr(gobject, propname, propval)


def assignkey(dictobject, keyname, keyval):
	''' Assign a value to a keyname in the specified dictionary object
		@input dictobject (dictionary like object): Object to which the key/value should be assigned
		@input keyname (str): Key name to which the value should be assigned
		@input keyname (object): Value to be assigned to the keyname
	'''
	dictobject[keyname] = keyval


def each(fn, items):
	'''	Execute function on each of the items in items
		@input fn (callable): Function to be executed
		@input items (iterable): 
	'''
	if not callable(fn): raise ValueError('Fn must be a callable function')
	for item in items: fn(item)


def pick(gobject, gkeys):
	'''	Return a dictionary which includes the property values from the object listed in gkeys
		@input gobject (Python object or dictionary)
		@input gkeys (list): List of property values to be retrieved from the object
		@returns dict: property names, values
	'''
	pickattr = (lambda gkey: gobject.get(gkey)) if isinstance(gobject, dict) \
		else (lambda gkey: getattr(gobject, gkey, None))
	gobjectvalues = map(pickattr, gkeys)
	return dict((gkey, gobjectvalues[i]) for i, gkey in enumerate(gkeys) if gobjectvalues[i] is not None)


def omit(gobject, gkeys):
	'''	Return a dictionary which includes the property values from the object. Omits the keys in gkeys.
		(Unlike pick, omit only works on dictionaries.)
		@input gobject (dict)
		@input gkeys (list): List of property values to be retrieved from the object
	'''
	allkeys = set(gobject.keys())
	blacklistkeys = set(gkeys or [])
	return pick(gobject, tuple(allkeys.difference(blacklistkeys)))