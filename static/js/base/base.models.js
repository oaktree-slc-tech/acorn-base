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
	related: undefined,

	initialize: function(attributes, options) {
		options = options || {};
		_.defaults(options, { related : {} });
		bmodel = this;
		// Default options
		this.related = {};
		// Add related model collections
		_.each(options.related, function(rcollection, rname){
			bmodel.addRelatedCollection(rname, rcollection);
		});
	},

	addCollection: function(group_name, cname, collection) {
		// Add a model collection to a named group object
		// @input group_name (string): Group to which the named collection should be added.
		//	The model must have a property name which matches the group name, otherwise
		//	an error will be thrown.
		// @input cname (string): Name of the collection to be added to the group
		//	object. Collections are indexed by the collection name.
		// @input collection (Backbone.Collection): Collection object to be added to the group
		var bmodel = this;
		if (!_.has(this, group_name)) throw new Error('addCollection(): The model does not have ' 
			+ 'a "' + group_name + '"" property ');
		if (!_.isObject(this[group_name])) throw new Error('addCollection(): ' + group_name 
			+ ' is not a JavaScript object')
		this[group_name][cname] = collection;
		this.listenTo(collection, 'add', function(rmodel){
			bmodel.trigger('related:model:add', rmodel);
			bmodel.trigger('related:collection:'+cname+':model:add', rmodel);
			bmodel.trigger('change');
			bmodel.trigger('change:related:')
		});
		this.listenTo(collection, 'remove', function(rmodel) {
			bmodel.trigger('related:model:remove', rmodel);
			bmodel.trigger('related:collection:'+cname+':model:remove', rmodel);
			bmodel.trigger('change');
			bmodel.trigger('change:related');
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
		this.addCollection('related', cname, collection);
	},

	toJSON: function(options) {
		options = options || {};
		var mjson = Backbone.Model.prototype.toJSON.apply(this, [options,]);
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
	initialize: function(initmodels, options) { this.modelname = options.modelname; }
});