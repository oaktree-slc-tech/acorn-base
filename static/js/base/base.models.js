// Backbone.js helper methods, models, and collections 
// which can be used to manage complex data structures
var GuruLabs = GuruLabs || {
	Models: {},
	Collections: {},
	Views: {},
};


// Helper functions

GuruLabs.remove_newlines = function(rstring) {
	return rstring.replace(/(\r\n|\n|\r)/gm,"");
}


// Base - Models and Collections

GuruLabs.Models.BaseModel = Backbone.Model.extend({
	// Base model from which all other Guru Labs models inherit

	// @property odefaults: Default parameters values which are added to the model
	// 	are part of the initialization
	// @property related (default={}): JS object which can be used to store named
	// 	collections of objects. When the model's toJSON method is called, all objects
	// 	in the collection 
	// @method override toJSON: Serializes model data to JSON. Includes the IDs
	//	of collections that have been added to "related"
	
	odefaults: {},
	related: {},
	initialize: function(attributes, options) {
		options = options || {};
		bmodel = this;
		// Default options
		_.defaults(options, _.extend(this.odefaults, _.pick(bmodel, 'related')));
		// Add option values to the model
		this.related = options.related;
	},
	toJSON: function() {
		var mjson = Backbone.Model.prototype.toJSON.apply(this);
		_.each(this.related, function(rcollection, rname){
			mjson[rname] =  _.pluck(rcollection.filter(function(model){
				return model.get('id') !== undefined;
			}), 'id');
		});
		return mjson;
	},
});

GuruLabs.Collections.BaseModelCollection = Backbone.Collection.extend({
	// Base collection from which all other Guru Labs collections inherit

	// @property modelname (default=undefined): Name of the collection model,
	//	when added to a model's related object, the modelname is frequently
	// 	used as the key. THe modelname can be passed as a parameter in the
	// 	options object

	modelname: undefined,
	model: GuruLabs.Models.BaseModel,
	initialize: function(options) { this.modelname = options.modelname; }
});