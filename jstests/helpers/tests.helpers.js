// Helper methods and classes that can be used for testing JavaScript objects

// Create application namespaces
GuruLabs.Tests = GuruLabs.Tests || _.clone(GuruLabs.namespace_structure, { deep: true });

// Test Helper Functions

GuruLabs.Tests.DummySocket = function(socketurl) {
	// Dummy socket construct which can be used for testing client websocket objects
	this.initialize.apply(this, [socketurl,]);
};
_.extend(GuruLabs.Tests.DummySocket.prototype, {
	initialize: function(socketurl) {
		this.socketurl = socketurl;
		this.send = sinon.spy();
	},
	open: function() {
		if (_.isFunction(this.onopen)) this.onopen();
	},
	message: function(msg) {
		if (_.isFunction(this.onmessage)) this.onmessage({ data: msg });
	},
	close: function() {
		if (_.isFunction(this.onclose)) this.onclose();
	}
});