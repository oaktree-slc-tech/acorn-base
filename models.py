# Base classes and helper methods for Guru Labs websites
import string
from django.db import models

from .helpers import classproperty, create_token
from . import apisettings as gapicodes


class GuruModelMixin(object):
	'''	Class which provides a set of model properties that allow for easy retrieval of 
		model name and application name, identification of a particular model instance,
		and the retrieval of related proeprty names.
	'''

	@classproperty
	def app_label(cls): return cls._meta.app_label.lower()

	@classproperty
	def model_label(cls): return cls._meta.object_name.lower()

	@classproperty
	def app_model_labels(cls): return cls.app_label, cls.model_label

	def __init__(self, *args, **kwargs):
		super(GuruModelMixin, self).__init__(*args, **kwargs)
		self._iid = None

	@property
	def iid(self):
		if self._iid is None:
			self._iid = create_token(4)
		return self._iid

	def updateData(self, key, value):
		'''Update the value for the provided key. Override to provide custom logic
			for updating custom types of data.'''

		if hasattr(self, key): setattr(self, key, value)

	@classproperty
	def rel_fieldnames(cls):
		for field in cls._meta.fields:
			if field.rel: yield field.name


class GuruTokenMixin(object):
	'''	Model mixin which adds methods for generating a token value (str) for a key
	'''
	def __init__(self, *args, **kwargs):
		super(GuruTokenMixin, self).__init__(*args, **kwargs)

	def createToken(self, token_chars=string.ascii_letters+string.digits, 
			token_length=gapicodes.TOKEN_LENGTH, prefix=''):
		'''	Create a token to uniquely identify the model
		'''
		token_attr = getattr(self, '_token_attr', self._meta.pk.name)
		setattr(self, token_attr, 
			create_token(token_chars=token_chars, token_length=token_length, prefix=prefix))
		return getattr(self, token_attr)

	def save(self, *args, **kwargs):
		''' Save model instance
		'''
		# Check model instance for token value
		token_attr = getattr(self, '_token_attr', self._meta.pk.name)
		if not getattr(self, token_attr, None): self.createToken()

		# Persist model to the database
		super(GuruTokenMixin, self).save(*args, **kwargs)


class GuruModel(GuruModelMixin, models.Model):
	'''	Base class for Guru Labs Django models. Provides convenience methods for retrieving the 
		model app name, model label, and other convenience properties for working with Guru Labs
		application components.

		@property iid: Temporary instance ID that uniquely identifies the model instance while
			instantiated. Two model instances with the same primary key will not share
			the same iid.
	'''
	class Meta:
		abstract = True
		verbose_name = 'Guru Labs Model Base Class'


class GuruTokenModel(GuruTokenMixin, GuruModel):
	'''	Base class for Guru Labs Djagno models which use a token as their primary key
	'''

	token = models.CharField(max_length=gapicodes.TOKEN_LENGTH, primary_key=True, editable=False)

	class Meta:
		abstract = True
		verbose_name = 'Guru Labs Token Model Base Class'
