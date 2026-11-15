from fastembed import TextEmbedding

class EmbeddingProvider:
    def embed(self, text):
        raise NotImplementedError

class FastEmbedProvider(EmbeddingProvider):
    def __init__(self, model="BAAI/bge-small-en-v1.5"):
        self.model = TextEmbedding(model_name=model, cache_dir="/tmp/fastembed")
    def embed(self, text):
        results = list(self.model.embed([text]))
        vector = results[0]
        return vector.tolist()

class FakeEmbeddingProvider(EmbeddingProvider):
    def embed(self, text):
        return [0.5] * 384