import logging, six

from django import forms
from guru.helpers.utils.object import omit

from ..errors import ConfigurationError, OperationError
from .helpers import EMPTY_FILTER_VALUES, filterform_empty_value

logger = logging.getLogger(__name__)


class GuruFilterForm(forms.Form):
	'''	Form which can be used to filter model results
	'''
	filtermodel = None
	omit_empty_filters = True
	empty_filter_values = EMPTY_FILTER_VALUES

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
		if self.omit_empty_filters:
			fparams = omit(fparams, [key for key,val in six.iteritems(fparams) 
				if filterform_empty_value(val, self.empty_filter_values)])

		logger.debug('Filter parameters: %r' % fparams)
		return self.getObjectManager().filter(**fparams)