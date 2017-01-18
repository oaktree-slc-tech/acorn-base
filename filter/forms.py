import logging, six

from django import forms
from guru.helpers.utils.object import omit

from ..errors import ConfigurationError, OperationError
from .helpers import EMPTY_FILTER_VALUES, filterform_empty_value

logger = logging.getLogger(__name__)


class GuruFilterForm(forms.Form):
	'''	Form which can be used to filter model results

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
	'''
	filtermodel = None
	
	omit_empty_filters = True
	empty_filter_values = EMPTY_FILTER_VALUES
	
	filterkey_transforms = {}

	def __init__(self, *args, **kwargs):
		self.filtermodel = kwargs.pop('filtermodel', self.filtermodel)
		super(GuruFilterForm, self).__init__(*args, **kwargs)

		# Verify view required components
		if not self.filtermodel:
			raise ConfigurationError('Unable to initialize filter form, invalid filter model: %r' % self.filtermodel)
	
	def getObjectManager(self):
		return self.filtermodel.objects

	def execute_filter(self, **fparams):
		'''	Retrieve model results which match the filter
		'''
		if not self.is_valid():
			raise OperationError('Unable to execute filter search, invalid filters specified. Errors: %s'
				% self.errors.as_json())

		fparams.update(self.cleaned_data)

		# Remove empty filter values from the parameters
		if self.omit_empty_filters:
			fparams = omit(fparams, [key for key,val in six.iteritems(fparams) 
				if filterform_empty_value(val, self.empty_filter_values)])

		# Transform filter parameters based on rules in filterkey_transforms
		for fkey, fval in list(six.iteritems(fparams)):
			if fkey in six.iterkeys(self.filterkey_transforms):
				fparams[self.filterkey_transforms.get(fkey)] = fparams.pop(fkey)

		logger.debug('Filter parameters: %r' % fparams)
		return self.getObjectManager().filter(**fparams)