from collections import OrderedDict
import six

from django.db import models

from . import apisettings as gapicodes
from .helpers.utils.conversion import unicode_or_none, int_or_none
from .validators import RelativeURLValidator

DJANGO_MODEL_FIELD_AUTOFIELD = 'AutoField'
DJANGO_MODEL_FIELD_CHARFIELD = 'CharField'

DJANGO_MODEL_FIELD_MAPPINGS = OrderedDict((
	(DJANGO_MODEL_FIELD_AUTOFIELD, int),
	(DJANGO_MODEL_FIELD_CHARFIELD, six.string_types),
))

DJANGO_MODEL_FIELD_CONVERSION = OrderedDict((
	(DJANGO_MODEL_FIELD_AUTOFIELD, int_or_none),
	(DJANGO_MODEL_FIELD_CHARFIELD, unicode_or_none),
))


def model_fields(fields, modelfieldclass, inheritance=True):
	'''	Retrieve a list of all fields associated with a specific model field class
		@input fields (iterable): Fields to be searched for instances of the model field class
		@input modelfieldclass (Model field class or iterable of classes): Model class to search for
		@input inheritance (bool, default=True): Use isinstance (which supports for checking for inheritance)
			when checking for the type of model field class. When false, just performs a simple type check
			without taking into account parent classes.
		@returns list of field names for the specified widget class
	'''
	typecheck = isinstance if inheritance else lambda field, fieldclass: type(field) in list(fieldclass)
	return [ field for field in fields if typecheck(field, modelfieldclass) ]


class RelativeURLField(models.CharField):
	'''	CharField which can be used to store relative application URLs/endpoints
	'''
	default_validators = [RelativeURLValidator,]
	description = 'Relative URL'
