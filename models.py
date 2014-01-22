# Base classes and helper methods for Guru Labs websites
from django.db import models


class GuruModel(models.Model):
	'''Base class for Guru Labs Django models'''

	@property
	def app_label(self): return self._meta.app_label.lower()

	@property
	def model_label(self): return self._meta.object_name.lower()

	@property
	def app_model_labels(self): return self.app_label, self.model_label

	class Meta:
		abstract = True
		verbose_name = 'Guru Labs Model Base Class'

	def updateData(self, key, value):
		'''Update the value for the provided key. Override to provide custom logic
			for updating custom types of data.'''

		if hasattr(self, key): setattr(self, key, value)
