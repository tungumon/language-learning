import { useEffect, useState } from 'react';
import createClient from 'openapi-fetch';
import type { components, paths } from './api/schema';

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
const api = createClient<paths>({ baseUrl: API_BASE });

export default function App() {
  const [cards, setCards] = useState<components['schemas']['Card'][]>([]);
  const [index, setIndex] = useState(0);
  const [revealed, setRevealed] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    api.GET('/api/cards')
      .then(({ data }) => {
        if (!data) throw new Error('Could not load the deck.');
        return data;
      })
      .then((result) => { if (active) setCards(result); })
      .catch(() => { if (active) setError('Could not load the deck. Refresh to try again.'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  async function rate(difficulty: components['schemas']['DifficultyUpdate']['difficulty']) {
    const card = cards[index];
    if (saving || !revealed || !card) return;
    setSaving(true);
    setError('');
    try {
      const { data: updated } = await api.PUT('/api/cards/{card_id}/difficulty', {
        params: { path: { card_id: card.id } },
        body: { difficulty },
      });
      if (!updated) throw new Error('Could not save your choice.');
      setCards((current) => current.map((item) => item.id === card.id ? updated : item));
      setIndex((current) => current + 1);
      setRevealed(false);
    } catch {
      setError('Could not save your choice. Please try again.');
    } finally {
      setSaving(false);
    }
  }

  const card = cards[index];
  const complete = !loading && cards.length > 0 && index === cards.length;

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand"><span className="brand-mark">W</span> Word by Word</div>
        <span className="course-label">ENGLISH <span aria-hidden="true">↔</span> KOREAN</span>
      </header>

      <div className="content">
        <div className="eyebrow"><span className="eyebrow-line" /> DAILY PRACTICE</div>
        <h1>A little practice<br /><em>goes a long way.</em></h1>
        <p className="intro">Take your time with each word. Flip the card to see its meaning, then tell us how it felt.</p>

        {loading && <p role="status" className="notice">Loading your cards…</p>}
        {!loading && !card && !complete && <p role="alert" className="notice">{error || 'No cards are available.'}</p>}

        {card && (
          <section className="review" aria-label="Flashcard review">
            <div className="review-meta"><span>YOUR FLASHCARDS</span><span>{String(index + 1).padStart(2, '0')} <span className="muted">/ {String(cards.length).padStart(2, '0')}</span></span></div>
            <div className="progress-track"><div className="progress-fill" style={{ width: `${((index + 1) / cards.length) * 100}%` }} /></div>
            <button type="button" className={`flashcard ${revealed ? 'is-revealed' : ''}`} onClick={() => { if (!saving) { setRevealed((value) => !value); setError(''); } }} aria-label={revealed ? 'Show English side' : 'Show Korean side'}>
              <span className="card-top"><span className="card-label">{revealed ? 'KOREAN' : 'ENGLISH'}</span><span className="card-icon" aria-hidden="true">↗</span></span>
              <span className="card-word" lang={revealed ? 'ko' : 'en'}>{revealed ? card.korean : card.english}</span>
              <span className="card-bottom">{revealed ? 'TAP TO SEE ENGLISH' : 'TAP TO REVEAL'} <span aria-hidden="true">↻</span></span>
            </button>
            <div className="choice-area">
              {revealed ? (
                <>
                  <p className="choice-prompt">How did this word feel?</p>
                  <div className="choices">
                    <button className="choice difficult" type="button" disabled={saving} onClick={() => rate('difficult')}><span aria-hidden="true">◒</span> Difficult</button>
                    <button className="choice easy" type="button" disabled={saving} onClick={() => rate('easy')}><span aria-hidden="true">✦</span> Easy</button>
                  </div>
                  {saving && <p role="status" className="feedback">Saving…</p>}
                  {error && <p role="alert" className="feedback error">{error}</p>}
                </>
              ) : <p className="flip-hint">Flip the card when you're ready</p>}
            </div>
          </section>
        )}

        {complete && (
          <section className="complete-card">
            <span className="complete-symbol" aria-hidden="true">✳</span>
            <span className="card-label">SESSION COMPLETE</span>
            <h2>Deck complete.</h2>
            <p>You reviewed all {cards.length} words. A little progress adds up.</p>
            <button className="restart" type="button" onClick={() => { setIndex(0); setRevealed(false); setError(''); }}>Start again <span aria-hidden="true">↗</span></button>
          </section>
        )}
      </div>
      <footer>ONE WORD AT A TIME <span aria-hidden="true">✳</span> KEEP GOING</footer>
    </main>
  );
}
