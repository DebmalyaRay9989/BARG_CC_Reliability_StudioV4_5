import io, zipfile, unittest
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from cloud_text import TextCorpus, bounded_tfidf
from document_pipeline import _extract_zip
from engine import prepare_documents
from advanced_audit import cluster_keywords

class CloudTextTests(unittest.TestCase):
    def test_large_corpus(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
            for i in range(100):
                z.writestr(f'{i}.txt', (f'group{i%5} receipt total payment '*4000)[:95000]+f' unique{i}')
        buf.seek(0)
        records, skipped=_extract_zip(buf,ocr=False)
        self.assertEqual(len(records),100)
        self.assertFalse(skipped)
        texts=TextCorpus(records)
        self.assertGreater(sum(map(len,texts)),8_000_000)
        for options in [dict(max_features=40,ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b'),dict(max_features=40,ngram_range=(1,2),stop_words='english')]:
            a=TfidfVectorizer(**options); b=TfidfVectorizer(**options)
            expected=a.fit_transform(texts); actual=bounded_tfidf(b,texts)
            np.testing.assert_array_equal(a.get_feature_names_out(),b.get_feature_names_out())
            np.testing.assert_allclose(expected.toarray(),actual.toarray(),atol=1e-12)
        self.assertEqual(len(prepare_documents(records,17)[0]),100)
        self.assertEqual(len(cluster_keywords(records,np.arange(100)%5)),5)
        store=records[0]._store
        store.cleanup()
