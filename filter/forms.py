from django import forms

from ..errors import ConfigurationError, OperationError


class GuruFilterForm(forms.Form):
	'''	Form which can be used to filter model results
	'''
	filtermodel = None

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
		return self.getObjectManager().filter(**fparams)