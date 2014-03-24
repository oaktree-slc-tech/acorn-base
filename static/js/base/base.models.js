// Backbone.js helper methods, models, and collections 
// which can be used to manage complex data structures
var GuruLabs = GuruLabs || {
	Models: {},
	Collections: {},
	Views: {},
};


// Helper data structures
GuruLabs._positive = ['true', 'positive', 'yes', '1', 'yup', 'y', 't']


// Helper functions

GuruLabs.remove_newlines = function(rstring) {
	// Remove new lines from the input string
	// @input rstring: String from which to remove all newline characters
	return rstring.replace(/(\r\n|\n|\r)/gm,"");
}

GuruLabs.str2bool = function(istring) {
	// Convert the input string value to a boolean
	return _.contains(GuruLabs._positive, istring.toLowerCase());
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
		_.defaults(options, _.extend(this.odefaults, { 'related' : {} }));
		// Add related model collections
		_.each(options.related, function(rcollection, rname){
			bmodel.addRelatedCollection(rname, rcollection);
		});
	},
	addRelatedCollection: function(cname, collection) {
		// Add related collection to the model
		// @signal: When new items are added to the collection, two events 
		// 	are triggered: "related:model:add" and 
		// 	"related:collection:{{ collection-name }}:model:add"
		// @signal: When items are removed from the collection, two evfents
		//	are triggered (similar to when events are added): "related:model:remove"
		//	and "related:collection:{{ collection-name }}:model:remove"

		var bmodel = this;
		this.related[cname] = collection;
		this.listenTo(collection, 'add', function(rmodel){
			bmodel.trigger('related:model:add', rmodel);
			bmodel.trigger('related:collection:'+cname+':model:add', rmodel);
			bmodel.trigger('change');
			bmodel.trigger('change:related:')
		});
		this.listenTo(collection, 'remove', function(rmodel){
			bmodel.trigger('related:model:remove', rmodel);
			bmodel.trigger('related:collection:'+cname+':model:remove', rmodel);
			bmodel.trigger('change');
			bmodel.trigger('change:related');
		});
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