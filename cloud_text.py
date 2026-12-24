"""Session-owned text spool and disk-backed corpus vocabulary construction."""
import tempfile
import sqlite3
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.sparse import vstack
from sklearn.feature_extraction.text import TfidfTransformer

class TextRecord(dict):
    def __init__(self, record, store, index):
        super().__init__(record)
        text = super().pop('text', '')
        self._store = store
        self._path = Path(store.name) / str(index)
        self._path.write_text(text, encoding='utf-8', errors='strict')
        super().__setitem__('text', '')
    def __getitem__(self, key):
        if key == 'text':
            return self._path.read_text(encoding='utf-8')
        return super().__getitem__(key)
    def get(self, key, default=None):
        return self[key] if key in self else default

class TextCorpus:
    def __init__(self, records): self.records = records
    def __iter__(self):
        for r in self.records: yield r.get('text', '')
    def __len__(self): return len(self.records)


def bounded_tfidf(vectorizer, texts):
    """Use original fast path for small corpora; disk vocabulary for large ones.
    Large path preserves analyzer, corpus term frequency selection and global IDF.
    Equal-frequency cutoff ties use sklearn's sorted vocabulary + numpy argsort.
    """
    if sum(map(len, texts)) <= 8_000_000:
        return vectorizer.fit_transform(texts)
    analyzer = vectorizer.build_analyzer()
    with tempfile.TemporaryDirectory(prefix='bargcc_vocab_') as tmp:
        db = sqlite3.connect(str(Path(tmp)/'terms.sqlite'))
        try:
            db.execute('PRAGMA cache_size=-4096')
            db.execute('CREATE TABLE terms (term TEXT PRIMARY KEY, count INTEGER NOT NULL) WITHOUT ROWID')
            for text in texts:
                counts = Counter(analyzer(text))
                db.executemany('INSERT INTO terms VALUES (?,?) ON CONFLICT(term) DO UPDATE SET count=count+excluded.count', counts.items())
            db.commit()
            n = db.execute('SELECT COUNT(*) FROM terms').fetchone()[0]
            if not n: raise ValueError('empty vocabulary')
            # Only integer frequencies and sort indices reside in RAM, not strings.
            freq = np.fromiter((r[0] for r in db.execute('SELECT count FROM terms ORDER BY term')), dtype=np.int64, count=n)
            chosen = np.sort((-freq).argsort()[:vectorizer.max_features]) if n > vectorizer.max_features else np.arange(n)
            del freq
            selected = set(chosen.tolist())
            vocab = {term: j for j,term in enumerate(term for i,(term,) in enumerate(db.execute('SELECT term FROM terms ORDER BY term')) if i in selected)}
        finally:
            db.close()
    from sklearn.feature_extraction.text import CountVectorizer
    counter = CountVectorizer(analyzer=analyzer, vocabulary=vocab, dtype=np.int64)
    batches=[]; batch=[]
    for text in texts:
        batch.append(text)
        if len(batch)==16:
            batches.append(counter.transform(batch)); batch=[]
    if batch: batches.append(counter.transform(batch))
    counts=vstack(batches,format='csr'); del batches
    transformer=TfidfTransformer(norm=vectorizer.norm,use_idf=vectorizer.use_idf,smooth_idf=vectorizer.smooth_idf,sublinear_tf=vectorizer.sublinear_tf)
    tf=transformer.fit_transform(counts)
    vectorizer.vocabulary_=vocab
    vectorizer.fixed_vocabulary_=True
    if vectorizer.use_idf: vectorizer.idf_=transformer.idf_
    return tf
