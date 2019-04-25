import logging, six, copy, inspect

from django.db.models import Model, Manager as ModelManager
from django.db.models.query import QuerySet
from django import forms

from guru.helpers.utils.object import omit

from ..errors import ConfigurationError, OperationError
from .helpers import EMPTY_FILTER_VALUES, filterform_empty_value

logger = logging.getLogger(__name__)


class GuruFilterForm(forms.Form):
	'''	Form which can be used to filter model results
	
		@form-field order_by (django.forms.MultipleChoiceField): A special field which allows for the
			results of a query to be ordered by the fields of the model. The choices property is 
			populated dynamically from the field names (and their corresponding inverted order_by
			counterparts -- e.g., -pk, -ctime, etc) at the time the form is initialized. Fields that should
			be omited from the list of order_by choices can be added to the order_by_exclude property.

		@property filtermodel (django.models.Model): Model which should be used to filter results
		@property omit_empty_filters (bool, default=True): Removes empty form values from the
			executed filter
		@property empty_filter_values (dict, default=EMPTY_FILTER_VALUES): Dictionary of empty
			values which should be omitted from query filters (used to determine if a value is considered empty)
		@property filterkey_transforms (dict, default=empty dict): Dictionary of filter key transforms which
			can be used to modify the name of the form field to a Django query set filter parameter. Example:

			{ 'term': 'term__icontains'}

			maps the filter form value "term" to the Django filter parameter 'term__icontains' that can be used
			to run a case-insensitive containerment test. Keys must be the name of fields assigned to the form,
			values must be valid Django queryset filter parameters (refer to the Django documentation for more
			information).

		@property omit_fields (iterable, default=empty iterable): Names of fields defined on the form which should 
			be omitted from the query constructed by the form. By default, all fields included on the form
			which meet other constraints will be used. This option is included because it can be useful to omit specific 
			fields and override the `execute_filter` method to provide custom logic or advanced conditions.
			An example of this might be the inclusion of an OR query.
	'''
	order_by = forms.MultipleChoiceField(required=False, choices=[('pk', 'Primary Key (Asc)'), ('-pk', 'Primary Key (Desc)')],
		help_text='Ordering which should be applied to the filter results.')

	filtermodel = None
	
	# Filter fields which should be omitted
	omit_empty_filters = True
	empty_filter_values = EMPTY_FILTER_VALUES
	omit_fields = tuple()

	order_by_exclude = tuple()
	order_by_transforms = {}
	
	filterkey_transforms = {}

	def __init__(self, *args, **kwargs):
		self.filtermodel = kwargs.pop('filtermodel', self.filtermodel)
		super(GuruFilterForm, self).__init__(*args, **kwargs)

		# Verify view required components
		if not isinstance(self.filtermodel, (Model, QuerySet)) and inspect.isclass(self.filtermodel) and not issubclass(self.filtermodel, (Model, QuerySet)):
			raise ConfigurationError('Unable to initialize filter form, invalid filter model: %r' % self.filtermodel)

		# Retrieve reference to the model class
		fmodelclass = self.filtermodel.model if isinstance(self.filtermodel, QuerySet) \
			else self.filtermodel.model if isinstance(self.filtermodel, ModelManager) else self.filtermodel

		# Add order_by choices from filter model fields
		self.fields.get('order_by').choices.extend(
			(f.name, '%s (Asc)' % f.verbose_name) for f in fmodelclass._meta.fields if not f.name in self.order_by_exclude)
		self.fields.get('order_by').choices.extend(
			('-%s' % f.name, '%s (Desc)' % f.verbose_name) for f in fmodelclass._meta.fields if not f.name in self.order_by_exclude)

		# Add order_by choices from order_by_transforms
		self.fields.get('order_by').choices.extend(
			(k, '%s (Asc)' % k) for k in six.iterkeys(self.order_by_transforms))
		self.fields.get('order_by').choices.extend(
			('-%s' % k, '%s (Asc)' % k) for k in six.iterkeys(self.order_by_transforms))

		# Create combined lookup for all order_by_transforms including both asc and desc
		self._otransforms = copy.deepcopy(self.order_by_transforms)
		self._otransforms.update(('-%s' % k, '-%s' % v) for k, v in six.iteritems(self.order_by_transforms) if not ('-%s' % k) in self._otransforms)

		# Order-by data processing to ensure that it is processed correctly
		if self.data.get('order_by'):

			# Split comma separated lists
			if isinstance(self.data.get('order_by'), six.string_types) and ',' in self.data.get('order_by'):
				self.data['order_by'] = self.data.get('order_by').split(',')

			# Re-code order_by to a list if only a single value is submitted
			if isinstance(self.data.get('order_by'), six.string_types):
				self.data['order_by'] = [self.data.get('order_by')]

	def clean(self, *args, **kwargs):
		cleaned_data = super(GuruFilterForm, self).clean(*args, **kwargs)
		return cleaned_data
	
	def getObjectManager(self):
		'''	Return the filtermodel associated with the filter form. The filtermodel may either be a model
			instance or a queryset. For queryset, the filtermodel is returned directly. For model instances,
			the model manager (objects) is returned.
		'''
		return self.filtermodel if isinstance(self.filtermodel, QuerySet) \
			else self.filtermodel.objects if (isinstance(self.filtermodel, Model) \
				or (inspect.isclass(self.filtermodel) and issubclass(self.filtermodel, Model))) \
			else self.filtermodel

	def execute_filter(self, **fparams):
		'''	Retrieve model results which match the filter
		'''
		if not self.is_valid():
			raise OperationError('Unable to execute filter search, invalid filters specified. Errors: %s'
				% self.errors.as_json())

		# Add form filter params (omit internal fields)
		fparams.update(omit(self.cleaned_data, ('order_by',)+tuple(self.omit_fields)))

		# Remove empty filter values from the parameters
		if self.omit_empty_filters:
			fparams = omit(fparams, [key for key,val in six.iteritems(fparams) 
				if filterform_empty_value(val, self.empty_filter_values)])

		# Transform filter parameters based on rules in filterkey_transforms
		for fkey, fval in list(six.iteritems(fparams)):
			if fkey in six.iterkeys(self.filterkey_transforms):
				fparams[self.filterkey_transforms.get(fkey)] = fparams.pop(fkey)

		# Retrieve filter results
		logger.debug('Filter parameters: %r' % fparams)
		queryset = self.getObjectManager().filter(**fparams)

		if self.cleaned_data.get('order_by'):
			oparams = tuple((self._otransforms.get(v) if v in self._otransforms else v) for v in self.cleaned_data.get('order_by'))
			logger.debug('Order by fields: %s' % ', '.join(oparams))
			queryset = queryset.order_by(*oparams)

		return queryset
