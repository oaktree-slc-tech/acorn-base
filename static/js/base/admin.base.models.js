// Backbone.js model classes used with the Django admin
var GuruLabsAdmin = GuruLabsAdmin || {
	Models: {},
	Collections: {},
	Views: {},
};

GuruLabsAdmin.Models.AdminBaseModel = GuruLabs.Models.BaseModel.extend({
	// Base model used with Guru Labs Django admin applications
	
	// @property createurl (default=undefined): URL where new model instance
	//	data should be sent: POST requests. Passed as part of the options array
	//	when a model is first instantiated.
	// @property updateurl (default=undefined): URL where updates to existing
	// 	models should sent: PUT, DELETE requests. Passed as part of the options
	//	array when a model is first instantiated.
	// @method url: Determines which URL should be used for sending updates based
	//	on whether the model exists on the server.
	
	createurl: undefined,
	updateurl: undefined,
	initialize: function(attributes, options) {
		GuruLabs.BaseModel.Model.prototype.initialize.apply(this, attributes, options);
		this.createurl = options.createurl;
		this.updateurl = options.updateurl;
	},
	url: function() {
		if (!_.isUndefined(this.createurl)) return this.createurl;
		else if (!_.isUndefined(this.updateurl)) return this.updateurl
	},
});

GuruLabsAdmin.Collections.AdminBaseCollection = GuruLabs.Collections.BaseModelCollection.extend({
	// Base collection used with Guru Labs Django admin applications
	model: GuruLabsAdmin.AdminBaseModel,
});