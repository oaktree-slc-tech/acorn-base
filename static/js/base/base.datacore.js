// Backbone.js and Epoxy models which introduce patterns and conventions followed by Guru Labs applications

GuruLabs.Models.GuruCoreDataBaseModel = _.extend(GuruLabs.Models.BaseModel.extend({}), 
	Backbone.Epoxy.Model.mixin(), {
	// Guru Labs Base Model with Epoxy data binding extensions and a toJSON method which 
	// omits Guru Labs operations params from output (such as `href-create` and `href-update`)
	// and combines the toJSON output from the Backbone.Epoxy models. The GuruCoreDataBaseModel
	// serves as the base for the GuruCoreDataModel below.

	initialize: function(attributes, options) {
		options = options || {};
		_.defaults(options, {  idAttribute: this.idAttribute, });
		this.idAttribute = options.idAttribute;
		
		// Apply base model initialization
		Backbone.Epoxy.Model.prototype.initialize.apply(this, [attributes, options]);
		GuruLabs.Models.BaseModel.prototype.initialize.apply(this, [attributes, options]);
	},

	toJSON: function(options) {
		// Combine JSON from Epoxy model with JSON from GuruLabs base model
		var mjson = Backbone.Epoxy.Model.prototype.toJSON.apply(this, arguments);
		_.extend(mjson, GuruLabs.Models.BaseModel.prototype.toJSON.apply(this, arguments));
		return mjson;
	}
});


GuruLabs.Models.GuruCoreDataModel = GuruLabs.Models.GuruCoreDataBaseModel.extend({
	// 	Base model class for Guru Labs data core models. Guru data core models provide
	//	methods for parsing JSON and 

	//	@option idAttribute (default='token'): Model attribute which should be used 
	//		as the unique identifer 

	idAttribute: 'token',
	
	parse: function(sresponse, options) {
		// 	Parse the response from the server to a set of model attributes
		//	1. Remove create and update URLs from the hash, add to the options hash
		sresponse = sresponse || {};
		options = options || {};
		_.defaults(options, {
			createurl: this.createurl,
			updateurl: this.updateurl,
		});

		// Filter out API responses from the server
		var attributes = _.omit(GuruLabs.Models.GuruCoreDataBaseModel.prototype.parse.apply(this, [sresponse, options]),
			GuruLabs.api.createurl, GuruLabs.api.updateurl);
		
		// Add update URL to the model
		if (sresponse[GuruLabs.api.updateurl]) {
			if ((!options.updateurl) | (options.updateurl != sresponse[GuruLabs.api.updateurl]))
				options.updateurl = sresponse[GuruLabs.api.updateurl];
		}
		this.updateurl = options.updateurl;
		
		// Add create URL to the model
		if (sresponse[GuruLabs.api.createurl]) {
			if ((!options.createurl) | (options.createurl != sresponse[GuruLabs.api.createurl]))
				options.createurl = sresponse[GuruLabs.api.createurl]
		}
		this.createurl = options.createurl;

		// Ensure that object number is represented as a number
		if (!_.isUndefined(sresponse.number) && !_.isNumber(sresponse.number))
			attributes.number = Number(sresponse.number);

		return attributes;
	},
	toJSON: function(options) {
		// 	Convert contents of the model to a JSON structure which can be used to send to the server or render templates.
		//	@options jstypes (bool, default=false): When true, returns JavaScript types and additional attributes.
		//		such as creation, access, or update URLs.
		options = options || {};
		var mjson = GuruLabs.Models.GuruCoreDataBaseModel.prototype.toJSON.apply(this, [options, ]);
		
		// Add the create/update url when the extended property set is requested
		if (options.jstypes) {
			if (this.createurl) mjson[GuruLabs.api.createurl] = this.createurl;
			if (this.updateurl) mjson[GuruLabs.api.updateurl] = this.updateurl;
		}

		// Add model CID when rendered with jstypes
		if (options.jstypes && !mjson.cid) mjson.cid = this.cid;

		return mjson;
	},
	retire: function() {
		// Trigger a `destroy:prep` prior to the triggering of the model's retire method.
		this.trigger('destroy:prep');
		GuruLabs.Models.GuruCoreDataBaseModel.prototype.retire.apply(this, arguments);
	}

});