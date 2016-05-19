# Base classes and helper methods for Guru Labs websites
import string
from django.db import models

from .helpers import classproperty, create_token
from . import apisettings as gapicodes


class GuruModel(models.Model):
	'''Base class for Guru Labs Django models'''

	@classproperty
	def app_label(cls): return cls._meta.app_label.lower()

	@classproperty
	def model_label(cls): return cls._meta.object_name.lower()

	@classproperty
	def app_model_labels(cls): return cls.app_label, cls.model_label

	class Meta:
		abstract = True
		verbose_name = 'Guru Labs Model Base Class'

	def updateData(self, key, value):
		'''Update the value for the provided key. Override to provide custom logic
			for updating custom types of data.'''

		if hasattr(self, key): setattr(self, key, value)

	@classproperty
	def rel_fieldnames(cls):
		for field in cls._meta.fields:
			if field.rel: yield field.name


class GuruTokenModel(GuruModel):
	'''	Base class for Guru Labs Djagno models which use a token as their primary key
	'''

	token = models.CharField(max_length=gapicodes.TOKEN_LENGTH, primary_key=True, editable=False)

	class Meta:
		abstract = True
		verbose_name = 'Guru Labs Token Model Base Class'

	def createToken(self, token_chars=string.ascii_letters+string.digits, 
			token_length=gapicodes.TOKEN_LENGTH, prefix=''):
		'''	Create a token to uniquely identify the model
		'''
		self.token = create_token(token_chars=token_chars, token_length=token_length, prefix=prefix)
		return self.token

	def save(self, *args, **kwargs):
		if not self.token: self.createToken()
		super(GuruTokenModel, self).save(*args, **kwargs)