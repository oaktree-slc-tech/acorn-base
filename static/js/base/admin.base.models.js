// Backbone.js model classes used with the Django admin

var AdminBaseModel = Backbone.Model.extend({
	createurl: undefined,
	updateurl: undefined,
});

var AdminBaseCollection = Backbone.Collection.extend({
	model: AdminBaseModel,
});