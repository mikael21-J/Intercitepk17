/*
  Live match view React app (standalone, no build step).
  This file is included via <script type="text/babel"> and expects React + ReactDOM to be loaded.
*/

const { useState, useEffect, useCallback, useRef } = React;

function loadDashboardState() {
  try {
    const raw = localStorage.getItem('adminDashboardState');
    if (!raw) return null;
    return JSON.parse(raw);
  } catch (error) {
    console.warn('Impossible de charger le state dashboard:', error);
    return null;
  }
}

function subscribeToDashboard(onUpdate) {
  const handler = (event) => {
    if (event.key !== 'adminDashboardState') return;
    if (!event.newValue) return;
    try {
      const parsed = JSON.parse(event.newValue);
      onUpdate(parsed);
    } catch (error) {
      console.warn('Erreur parsing dashboard state', error);
    }
  };

  window.addEventListener('storage', handler);
  return () => window.removeEventListener('storage', handler);
}

function MatchTimer({ status, timerStartedAt, timerOffset }) {
  const [seconds, setSeconds] = useState(() => {
    const base = timerOffset || 0;
    if (!timerStartedAt) return base;
    return base + Math.floor((Date.now() - timerStartedAt) / 1000);
  });

  useEffect(() => {
    if (!timerStartedAt) {
      setSeconds(timerOffset || 0);
      return;
    }

    const interval = setInterval(() => {
      setSeconds((timerOffset || 0) + Math.floor((Date.now() - timerStartedAt) / 1000));
    }, 1000);

    return () => clearInterval(interval);
  }, [timerStartedAt, timerOffset]);

  const minutes = Math.floor(seconds / 60);
  const secs = seconds % 60;
  const formatted = `${minutes}:${String(secs).padStart(2, '0')}`;

  return <span className="text-xs text-slate-400">{status === 'not_started' ? '00:00' : formatted}</span>;
}

function Button({ children, className = '', variant = 'primary', size = 'md', ...props }) {
  const base =
    'inline-flex items-center justify-center font-semibold rounded-lg transition-all focus:outline-none focus:ring-2 focus:ring-primary/50';
  const variants = {
    primary: 'bg-primary text-background-dark hover:bg-primary/90',
    secondary: 'bg-slate-800 text-white hover:bg-slate-700',
    destructive: 'bg-red-600 text-white hover:bg-red-500',
    outline: 'border border-slate-700 text-white hover:bg-white/10',
    ghost: 'bg-transparent text-white hover:bg-white/10',
  };
  const sizes = {
    sm: 'px-3 py-2 text-xs',
    md: 'px-4 py-2 text-sm',
    lg: 'px-5 py-3 text-sm',
  };

  return (
    <button className={`${base} ${variants[variant] || variants.primary} ${sizes[size] || sizes.md} ${className}`.trim()} {...props}>
      {children}
    </button>
  );
}

function Card({ children, className = '' }) {
  return <div className={`bg-background-dark border border-slate-800 rounded-xl shadow-sm ${className}`.trim()}>{children}</div>;
}

function CardContent({ children, className = '' }) {
  return <div className={`p-5 ${className}`.trim()}>{children}</div>;
}

function CardHeader({ children, className = '' }) {
  return <div className={`p-5 border-b border-slate-800 ${className}`.trim()}>{children}</div>;
}

function LiveView() {
  const [state, setState] = useState({ matches: [], updatedAt: Date.now() });
  const [connected, setConnected] = useState(true);
  const [toasts, setToasts] = useState([]);

  const connectionTimeoutRef = useRef(null);
  const prevEventsRef = useRef({});
  const prevStatusRef = useRef({});
  const firstRenderRef = useRef(true);

  const addToast = (message) => {
    const id = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
    setToasts((prev) => [...prev, { id, message }]);
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 5000);
  };

  const apiFetchMatch = useCallback(async () => {
    const matchId = window.LIVE_VIEW_MATCH_ID;
    if (!matchId) return;

    try {
      const response = await fetch(`/api/public/match/${matchId}/live/`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();

      const mapped = {
        matchId: data.match_id,
        teamA: data.team_a?.name || 'A',
        teamB: data.team_b?.name || 'B',
        scoreA: data.team_a?.score ?? 0,
        scoreB: data.team_b?.score ?? 0,
        status: data.status || 'upcoming',
        timerStartedAt: data.timer_started_at ? new Date(data.timer_started_at).getTime() : null,
        timerOffset: data.timer_offset ?? 0,
        events: (data.events || []).map((evt) => ({
          id: evt.id,
          type: evt.type,
          minute: evt.minute,
          playerName: evt.player?.name || '',
          team: evt.player?.team || null,
        })),
        phase: data.period ? `Période ${data.period}` : '',
        date: '',
      };

      setState({ matches: [mapped], updatedAt: Date.now() });
      setConnected(true);
    } catch (err) {
      console.warn('Erreur API live match:', err);
      setConnected(false);
    }
  }, []);

  useEffect(() => {
    apiFetchMatch();
    const interval = setInterval(apiFetchMatch, 2000);
    return () => clearInterval(interval);
  }, [apiFetchMatch]);

  useEffect(() => {
    if (!state || !state.matches) return;

    // Initialize baseline on first render
    if (firstRenderRef.current) {
      const map = {};
      const statusMap = {};
      state.matches.forEach((m) => {
        map[m.matchId] = (m.events || []).map((e) => e.id);
        statusMap[m.matchId] = m.status;
      });
      prevEventsRef.current = map;
      prevStatusRef.current = statusMap;
      firstRenderRef.current = false;
      return;
    }

    // Detect new events and status changes to show toast notifications
    const newEventMap = {};
    const newStatusMap = {};

    state.matches.forEach((m) => {
      const currentIds = (m.events || []).map((e) => e.id);
      const prevIds = prevEventsRef.current[m.matchId] || [];
      const addedIds = currentIds.filter((id) => !prevIds.includes(id));

      const prevStatus = prevStatusRef.current[m.matchId];
      if (prevStatus && prevStatus !== m.status) {
        const statusLabel =
          m.status === 'first_half' || m.status === 'second_half'
            ? 'Match en cours'
            : m.status === 'half_time'
            ? 'Mi-temps'
            : m.status === 'finished'
            ? 'Match terminé'
            : 'Statut mis à jour';
        const statusIcon = m.status === 'finished' ? '✅' : '🔔';
        addToast(`${statusIcon} ${statusLabel} • ${m.teamA} vs ${m.teamB}`);
      }

      if (addedIds.length) {
        const addedEvents = (m.events || []).filter((e) => addedIds.includes(e.id));
        addedEvents.forEach((evt) => {
          const label =
            evt.type === 'goal'
              ? 'But'
              : evt.type === 'yellow_card'
              ? 'Carton jaune'
              : evt.type === 'red_card'
              ? 'Carton rouge'
              : 'Remplacement';

          const icon =
            evt.type === 'goal'
              ? '⚽'
              : evt.type === 'yellow_card'
              ? '🟨'
              : evt.type === 'red_card'
              ? '🟥'
              : '🔄';

          addToast(`${icon} ${label} • ${evt.playerName} (${m.teamA} vs ${m.teamB})`);
        });
      }

      newEventMap[m.matchId] = currentIds;
      newStatusMap[m.matchId] = m.status;
    });

    prevEventsRef.current = newEventMap;
    prevStatusRef.current = newStatusMap;
  }, [state]);

  const goBack = () => {
    const backUrl = window.LIVE_VIEW_BACK_URL || '/dashboard/';
    window.location.href = backUrl;
  };

  if (!state || !state.matches || state.matches.length === 0) {
    return (
      <div className="container mx-auto px-4 py-12">
        <Button variant="ghost" onClick={goBack} className="mb-6">
          ← Retour
        </Button>
        <div className="text-center py-20">
          <div className="mx-auto mb-4 w-12 h-12 flex items-center justify-center rounded-full bg-slate-800">
            <span className="text-2xl">📡</span>
          </div>
          <h2 className="font-heading text-2xl text-foreground mb-2">Aucun match en cours</h2>
          <p className="text-muted-foreground">
            L'administrateur n'a pas encore lancé de match. Cette page se mettra à jour automatiquement.
          </p>
        </div>
      </div>
    );
  }

  const liveStatuses = ['live', 'paused', 'first_half', 'second_half', 'half_time'];
  const liveMatches = state.matches.filter((m) => liveStatuses.includes(m.status));
  const otherMatches = state.matches.filter((m) => !liveStatuses.includes(m.status));

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="fixed top-4 right-4 z-50 flex flex-col gap-2">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className="min-w-[260px] rounded-xl border border-slate-700 bg-background-dark/80 px-4 py-3 text-sm text-white shadow-lg backdrop-blur"
          >
            {toast.message}
          </div>
        ))}
      </div>

      <div className="flex items-center justify-between mb-8">
        <div>
          <Button variant="ghost" onClick={goBack} className="mb-2">
            ← Retour
          </Button>
          <h1 className="font-heading text-3xl font-bold text-gradient-gold">Matchs en Direct</h1>
        </div>
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <span className={`h-4 w-4 rounded-full ${connected ? 'bg-primary' : 'bg-red-500'}`} />
          <span>{connected ? 'En direct' : 'Hors ligne'}</span>
        </div>
      </div>

      {/* Live matches */}
      {liveMatches.length > 0 && (
        <div className="mb-8">
          <h2 className="font-heading text-xl font-bold text-foreground mb-4 flex items-center gap-2">
            <span className="h-2 w-2 bg-primary rounded-full animate-pulse" />
            En cours
          </h2>
          <div className="grid gap-6 lg:grid-cols-2">
            {liveMatches.map((match) => (
              <div key={match.matchId} className="transform transition-all hover:scale-[1.01]">
                <Card className="border-primary/30 shadow-lg">
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-muted-foreground">{match.phase}</span>
                      <MatchTimer
                        status={match.status}
                        timerStartedAt={match.timerStartedAt}
                        timerOffset={match.timerOffset}
                      />
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center justify-between py-4">
                      <div className="text-center flex-1">
                        <p className="font-heading text-lg font-bold text-foreground">{match.teamA}</p>
                      </div>
                      <div className="text-center px-6">
                        <p className="font-heading text-5xl font-bold text-primary">
                          {match.scoreA} - {match.scoreB}
                        </p>
                      </div>
                      <div className="text-center flex-1">
                        <p className="font-heading text-lg font-bold text-foreground">{match.teamB}</p>
                      </div>
                    </div>

                    {match.events && match.events.length > 0 && (
                      <div className="mt-4 space-y-2 border-t border-slate-800 pt-4">
                        {match.events
                          .slice()
                          .reverse()
                          .map((evt) => (
                            <div
                              key={evt.id}
                              className={`flex items-center gap-3 text-sm ${
                                evt.team === 'A' ? '' : 'flex-row-reverse text-right'
                              }`}
                            >
                              <span className="font-mono text-xs font-bold text-primary min-w-[30px]">
                                {evt.minute}'
                              </span>
                              <span className="text-lg">
                                {evt.type === 'goal'
                                  ? '⚽'
                                  : evt.type === 'yellow_card'
                                  ? '🟨'
                                  : evt.type === 'red_card'
                                  ? '🟥'
                                  : '🔄'}
                              </span>
                              <div>
                                <span className="font-medium text-foreground">{evt.playerName}</span>
                                {evt.assist && (
                                  <span className="text-muted-foreground text-xs ml-1">
                                    (Passe: {evt.assist})
                                  </span>
                                )}
                                {evt.playerOut && (
                                  <span className="text-muted-foreground text-xs ml-1">
                                    ↔ {evt.playerOut}
                                  </span>
                                )}
                              </div>
                            </div>
                          ))}
                      </div>
                    )}
                  </CardContent>
                </Card>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Other matches */}
      {otherMatches.length > 0 && (
        <div>
          <h2 className="font-heading text-xl font-bold text-foreground mb-4">Autres matchs</h2>
          <div className="grid gap-4 lg:grid-cols-2">
            {otherMatches.map((match) => (
              <Card
                key={match.matchId}
                className={match.status === 'finished' ? 'opacity-70' : ''}
              >
                <CardContent className="py-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-muted-foreground">{match.phase}</span>
                    <span
                      className={`text-xs px-2 py-0.5 rounded-full ${
                        match.status === 'finished'
                          ? 'bg-muted/30 text-muted-foreground'
                          : match.status === 'live' || match.status === 'paused'
                          ? 'bg-primary/10 text-primary'
                          : 'bg-yellow-600/20 text-yellow-400'
                      }`}
                    >
                      {match.status === 'finished'
                        ? 'Terminé'
                        : match.status === 'live'
                        ? 'En direct'
                        : match.status === 'paused'
                        ? 'En pause'
                        : 'À venir'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between mt-3">
                    <span className="font-heading font-bold text-foreground">{match.teamA}</span>
                    <span className="font-heading text-2xl font-bold text-foreground">
                      {match.scoreA} - {match.scoreB}
                    </span>
                    <span className="font-heading font-bold text-foreground">{match.teamB}</span>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// Hydrate into the DOM
const liveRoot = document.getElementById('live-view-root');
if (liveRoot) {
  const root = ReactDOM.createRoot(liveRoot);
  root.render(<LiveView />);
}
