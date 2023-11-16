import logging
from decimal import Decimal

import django
from django import forms
from django.db.models import Model, Q
if django.VERSION[0] >= 4:
	from django.utils.encoding import force_str as force_text
else: from django.utils.encoding import force_text

from ..db import DJANGO_MODEL_FIELD_MAPPINGS, DJANGO_MODEL_FIELD_CONVERSION
from ..helpers.utils.general import unique_ordered_sequence
from ..helpers import omit
from ..errors import ConfigurationError

logger = logging.getLogger(__name__)


class GuruTemporalMixin(object):
	'''	Mixin object which does type checking to ensure that the value provided
		can be sucessfully converted to a date tinme.
	'''
	def to_python(self, value, *args, **kwargs):
		value = value or ''
		if isinstance(value, int):
			raise ValidationError(
				'Invalid data type, time fields require a valid encoded string', code='invalid')
		return super(GuruTemporalMixin, self).to_python(value, *args, **kwargs)


class GuruDateField(GuruTemporalMixin, forms.DateField):
	'''	Date time field that can be used with None or int values
	'''


class GuruDateTimeField(GuruTemporalMixin, forms.DateTimeField):
	'''	Date/time field that can be used with None or int values
	'''


# Form Fields

class OrderedModelMultipleChoiceField(forms.ModelMultipleChoiceField):
	'''	Model choice field implementation which preserves the order of the elements
	'''
	def _check_values(self, form_value):
		'''	Given a list of possible PK values, return an iterable of the corresponding objects.
			Raises a ValidationError if a given value is invalid (not a valid PK, not in the queryset).
		'''
		# Create an iterable 
		form_value_unique = frozenset(form_value)
		models_db = super(OrderedModelMultipleChoiceField, self)._check_values(form_value)

		# Map the validated models from the database into the correct order
		def order_models(model_id):
			return next((dbmodel for dbmodel in models_db if dbmodel.pk == force_text(model_id)))

		return list(map(order_models, unique_ordered_sequence(form_value)))


class UserModelMultipleChoiceField(forms.ModelMultipleChoiceField):
	'''	Model choice field implementation which allows for looking up a user by multiple criteria
		including primary key and a user-specified value.

		@property user_field_lookup (str, default='username'): The seconary field which 
			should be used by the field for looking up users.
	'''

	user_field_lookup = 'username'

	def __init__(self, *args, **kwargs):
		self.user_field_lookup = kwargs.pop('user_field_lookup', self.user_field_lookup)
		super(UserModelMultipleChoiceField, self).__init__(*args, **kwargs)

	def _check_values(self, form_value):
		'''	Given a list of possible PK values, split the lists into a set of query criteria that can
			be applied to the pk field and to the secondary lookup field, construct the query and return
			the results.
		'''
		# Determine if field types can be converted successfully
		field_pk = self.queryset.model._meta.get_field(self.queryset.model._meta.pk.name)
		field_user_lookup = self.queryset.model._meta.get_field(self.user_field_lookup)
		if (not field_pk.get_internal_type() in DJANGO_MODEL_FIELD_MAPPINGS.keys()) \
			or (not  field_user_lookup.get_internal_type() in DJANGO_MODEL_FIELD_MAPPINGS.keys()):
			raise OperationError('Unable to construct a query for the user model associated with the field. '
				+ 'guru.db is unable to convert the query value to the corresponding field types required.')

		# Construct the pk field values and the secondary field values
		pks_set = frozenset(filter(lambda val: val is not None, 
			map(DJANGO_MODEL_FIELD_CONVERSION.get(field_pk.get_internal_type()), form_value)))
		user_lookup_set = frozenset(filter(lambda val: val is not None, 
			map(DJANGO_MODEL_FIELD_CONVERSION.get(field_user_lookup.get_internal_type()), form_value)))

		return list(self.queryset.filter(Q(**{ field_pk.name+'__in': pks_set }) 
			| Q(**{ field_user_lookup.name+'__in': user_lookup_set })))


# Fields designed for working with built-in models

class UserModelChoiceField(forms.ModelChoiceField):
	'''	Custom ModelChoiceField designed to work with the built-in Django user model which allows
		for the field value to either be the model primary key (ModelChoiceField default) or 
		a secondary field. By default the username is used for secondary field lookup. It is possible
		to alter the field by modifying the user_field_lookup property of the class.
	'''

	user_field_lookup = 'username'

	def __init__(self, *args, **kwargs):
		self.user_field_lookup = kwargs.pop('user_field_lookup', self.user_field_lookup)
		super(UserModelChoiceField, self).__init__(*args, **kwargs)

	def to_python(self, value):
		'''	Attempt to retrieve the user model using the username (first) or primary key (second)
		'''
		# Check the value can be converted to the proper types for the pk field and the user field automatically
		field_pk = self.queryset.model._meta.get_field(self.queryset.model._meta.pk.name)
		field_user_lookup = self.queryset.model._meta.get_field(self.user_field_lookup)
		if (not field_pk.get_internal_type() in DJANGO_MODEL_FIELD_MAPPINGS.keys()) \
			or (not  field_user_lookup.get_internal_type() in DJANGO_MODEL_FIELD_MAPPINGS.keys()):
			raise OperationError('Unable to construct a query for the user model associated with the field. '
				+ 'guru.db is unable to convert the query value to the corresponding field types required.')

		# Build the query and try to retrieve the value
		try:
			return self.queryset.get(
				Q(pk=value 
					if isinstance(value, DJANGO_MODEL_FIELD_MAPPINGS.get(field_pk.get_internal_type())) 
					else None) 
				| Q(**{ self.user_field_lookup: value 
					if isinstance(value, DJANGO_MODEL_FIELD_MAPPINGS.get(field_user_lookup.get_internal_type()))
					else None }))
		except (ValueError, TypeError, self.queryset.model.DoesNotExist): pass
		except Exception as err: raise err
		
		return super(UserModelChoiceField, self).to_python(value)


class RoundingDecimalField(forms.DecimalField):
	'''	Form field which rounds form inputs to a specified number of decimal places.
		By default, the number of decimal places specified by the model isused.
	'''
	def __init__(self, *args, **kwargs):
		super(RoundingDecimalField, self).__init__(*args, **kwargs)

		for fname in ('decimal_places', 'max_digits'):

			if getattr(self, fname, None) is None:
				raise ConfigurationError(('Unable to initialize rounding decimal form field, invalid '
					+ '%s option.') % fname)

	def to_python(self, value):
		value = super(RoundingDecimalField, self).to_python(value)
		if value is not None:
			return value.quantize(Decimal(10) ** -self.decimal_places)
		return value
