/*
  Admin dashboard React app (standalone, no build step).
  This file is included via <script type="text/babel"> and expects React + ReactDOM to be loaded.
*/

console.log('[AdminDashboardReact] loaded');
const { useState, useEffect, useCallback } = React;

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
  return null;
}

function csrfFetch(url, options = {}) {
  const csrfToken = getCookie('csrftoken');
  const defaultHeaders = {
    'X-Requested-With': 'XMLHttpRequest',
  };

  if (csrfToken) {
    defaultHeaders['X-CSRFToken'] = csrfToken;
  }

  const opts = {
    credentials: 'include',
    ...options,
    headers: {
      ...defaultHeaders,
      ...(options.headers || {}),
    },
  };

  return fetch(url, opts);
}

function getQueryParam(name) {
  const params = new URLSearchParams(window.location.search);
  return params.get(name);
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

function Input(props) {
  return (
    <input
      {...props}
      className={`w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-primary/30 transition-all ${props.className || ''}`.trim()}
    />
  );
}

function Card({ children, className = '', ...props }) {
  return (
    <div
      className={`bg-background-dark border border-slate-800 rounded-xl shadow-sm ${className}`.trim()}
      {...props}
    >
      {children}
    </div>
  );
}

function CardHeader({ children, className = '' }) {
  return <div className={`p-5 border-b border-slate-800 ${className}`.trim()}>{children}</div>;
}

function CardContent({ children, className = '' }) {
  return <div className={`p-5 ${className}`.trim()}>{children}</div>;
}

function CardTitle({ children, className = '' }) {
  return <h2 className={`text-xl font-bold ${className}`.trim()}>{children}</h2>;
}

function Select({ value, onValueChange, children, className = '' }) {
  return (
    <select
      className={`w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-white focus:outline-none focus:border-primary focus:ring-primary/30 transition-all ${className}`.trim()}
      value={value}
      onChange={(e) => onValueChange(e.target.value)}
    >
      {children}
    </select>
  );
}

function MatchTimer({ status, timerStartedAt, timerOffset }) {
  const seconds = timerOffset || 0;

  const minutes = Math.floor(seconds / 60);
  const secs = seconds % 60;
  const formatted = `${minutes}:${String(secs).padStart(2, '0')}`;

  return <span className="text-xs text-slate-400">{status === 'not_started' ? '00:00' : formatted}</span>;
}

function MatchEventIcon({ type }) {
  if (type === 'goal') return '⚽';
  if (type === 'yellow_card') return '🟨';
  if (type === 'red_card') return '🟥';
  if (type === 'substitution') return '🔄';
  return 'ℹ️';
}

function AdminPanel() {
  const [authenticated, setAuthenticated] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(true);

  const [matches, setMatches] = useState([]);
  const [teams, setTeams] = useState([]);
  const [selectedMatchId, setSelectedMatchId] = useState(() => getQueryParam('match') || getQueryParam('match_id'));
  const [selectedMatch, setSelectedMatch] = useState(null);

  const [newMatchTeamA, setNewMatchTeamA] = useState('');
  const [newMatchTeamB, setNewMatchTeamB] = useState('');
  const [newMatchDate, setNewMatchDate] = useState('');
  const [createMatchError, setCreateMatchError] = useState('');
  const [createMatchSuccess, setCreateMatchSuccess] = useState('');

  const [eventType, setEventType] = useState('goal');
  const [eventTeam, setEventTeam] = useState('A');
  const [playerName, setPlayerName] = useState('');
  const [assistName, setAssistName] = useState('');
  const [playerOut, setPlayerOut] = useState('');

  const loadDashboard = useCallback(async () => {
    try {
      const res = await csrfFetch('/api/dashboard/admin/');
      if (!res.ok) throw new Error('Non autorisé');
      const data = await res.json();
      const matches = data.matches || data.todays_matches || data.recent_matches || [];
      setMatches(matches);
      setTeams(data.teams || []);
      setAuthenticated(true);
      setLoginError('');
    } catch (err) {
      setAuthenticated(false);
    } finally {
      setLoading(false);
    }
  }, [selectedMatchId]);

  const loadMatch = useCallback(
    async (matchId) => {
      if (!matchId) return;
      const normalizedMatchId = String(matchId);

      try {
        const res = await csrfFetch(`/dashboard/admin/match/${normalizedMatchId}/`);
        if (!res.ok) throw new Error('Erreur lors du chargement du match');
        const data = await res.json();

        setSelectedMatchId(normalizedMatchId);
        setSelectedMatch({
          matchId: data.match.id,
          teamA: data.match.team_a,
          teamB: data.match.team_b,
          status: data.match.status,
          scoreA: data.match.score_a,
          scoreB: data.match.score_b,
          timerStartedAt: data.live_state.is_running ? Date.now() - (data.live_state.elapsed_time || 0) * 1000 : null,
          timerOffset: data.live_state.elapsed_time || 0,
          events: data.events.map((evt) => ({
            id: evt.id,
            type: evt.type,
            minute: evt.minute,
            team: evt.team,
            playerName: evt.player_name,
          })),
        });

        setMatches((prev) => {
          const exists = prev.some((m) => String(m.id) === normalizedMatchId);
          if (exists) return prev;
          return [
            ...prev,
            {
              id: data.match.id,
              team_a: { name: data.match.team_a },
              team_b: { name: data.match.team_b },
              date: '—',
              status: data.match.status,
              score_a: data.match.score_a,
              score_b: data.match.score_b,
            },
          ];
        });
      } catch (err) {
        console.error(err);
      }
    },
    []
  );

  const performAction = useCallback(
    async (matchId, action) => {
      if (!matchId) return;
      try {
        const res = await csrfFetch(`/dashboard/admin/match/${matchId}/`, {
          method: 'POST',
          body: new URLSearchParams({ action }),
        });
        if (!res.ok) throw new Error('Action échouée');
        const data = await res.json();

        if (action === 'delete_match') {
          setMatches((prev) => prev.filter((m) => m.id !== matchId));
          if (selectedMatchId === matchId) {
            setSelectedMatchId(null);
            setSelectedMatch(null);
          }
          return;
        }

        if (selectedMatchId === matchId) {
          setSelectedMatch((prev) => ({
            ...prev,
            status: data.match.status,
            scoreA: data.match.score_a,
            scoreB: data.match.score_b,
            events: data.events.map((evt) => ({
              id: evt.id,
              type: evt.type,
              minute: evt.minute,
              team: evt.team,
              playerName: evt.player_name,
            })),
          }));
        }
        setMatches((prev) => prev.map((m) => (m.id === matchId ? { ...m, status: data.match.status, score_a: data.match.score_a, score_b: data.match.score_b } : m)));
      } catch (err) {
        console.error(err);
      }
    },
    [selectedMatchId]
  );

  const handleLogin = async () => {
    try {
      const res = await csrfFetch('/dashboard/admin/login/', {
        method: 'POST',
        body: new URLSearchParams({ username, password }),
      });
      const data = await res.json();
      if (!res.ok) {
        setLoginError(data.error || 'Échec de la connexion');
        return;
      }
      setLoginError('');
      setAuthenticated(true);
      await loadDashboard();
    } catch (err) {
      setLoginError('Échec de la connexion');
      console.error(err);
    }
  };

  const logout = async () => {
    try {
      await csrfFetch('/dashboard/admin/logout/', { method: 'POST' });
    } catch (err) {
      console.warn('Logout request failed', err);
    }

    setAuthenticated(false);
    setSelectedMatch(null);
    setSelectedMatchId(null);
    setMatches([]);

    // Redirect to login page after logout
    window.location.href = '/dashboard/admin/login/';
  };

  const createMatch = async () => {
    setCreateMatchError('');
    setCreateMatchSuccess('');

    if (!newMatchTeamA || !newMatchTeamB) {
      setCreateMatchError('Veuillez sélectionner deux équipes.');
      return;
    }

    if (newMatchTeamA === newMatchTeamB) {
      setCreateMatchError('Les équipes doivent être différentes.');
      return;
    }

    try {
      const res = await csrfFetch('/api/dashboard/admin/create_match/', {
        method: 'POST',
        body: new URLSearchParams({
          team_a: newMatchTeamA,
          team_b: newMatchTeamB,
          date: newMatchDate,
        }),
      });

      const data = await res.json();
      if (!res.ok) {
        setCreateMatchError(data.error || 'Erreur lors de la création du match.');
        return;
      }

      setCreateMatchSuccess('Match créé avec succès !');
      setMatches((prev) => [data.match, ...prev]);
      setNewMatchTeamA('');
      setNewMatchTeamB('');
      setNewMatchDate('');

      // If the newly created match is today, select it automatically
      setSelectedMatchId(String(data.match.id));
    } catch (err) {
      console.error(err);
      setCreateMatchError('Erreur lors de la création du match.');
    }
  };

  const goBack = () => {
    const backUrl = window.ADMIN_DASHBOARD_BACK_URL || '/dashboard/';
    window.location.href = backUrl;
  };

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  useEffect(() => {
    if (!matches.length) return;

    const urlMatchId = getQueryParam('match') || getQueryParam('match_id');
    if (urlMatchId) {
      // Si le match demandée est déjà dans la liste, on la sélectionne.
      if (matches.some((m) => String(m.id) === urlMatchId)) {
        setSelectedMatchId(urlMatchId);
      } else {
        // Si le match n'est pas encore dans la liste (par ex. match futur), on le charge.
        loadMatch(urlMatchId);
      }
      return;
    }

    if (!selectedMatchId) {
      setSelectedMatchId(String(matches[0].id));
    }
  }, [matches, selectedMatchId, loadMatch]);

  useEffect(() => {
    if (selectedMatchId) {
      loadMatch(selectedMatchId);
    }
  }, [selectedMatchId, loadMatch]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-12 text-center">
        <p className="text-lg">Chargement...</p>
      </div>
    );
  }

  if (!authenticated) {
    return (
      <div className="container mx-auto px-4 py-12 max-w-md">
        <Button variant="ghost" onClick={goBack} className="mb-6">
          <span className="material-symbols-outlined text-base mr-2">arrow_back</span>
          Retour
        </Button>
        <Card>
          <CardHeader className="text-center">
            <div className="mx-auto p-3 rounded-full bg-primary/10 w-fit mb-2">
              <span className="material-symbols-outlined text-2xl text-primary">lock</span>
            </div>
            <CardTitle className="font-heading text-2xl">Connexion Admin</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Input
              placeholder="Nom d'utilisateur"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleLogin()}
            />
            <Input
              type="password"
              placeholder="Mot de passe"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleLogin()}
            />
            {loginError && <p className="text-destructive text-sm">{loginError}</p>}
            <Button className="w-full" onClick={handleLogin}>
              Se connecter
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const activeMatches = matches.filter((m) => m.status !== 'finished');
  const finishedMatches = matches.filter((m) => m.status === 'finished');
  const hasMatches = activeMatches.length > 0 || finishedMatches.length > 0;

  if (!hasMatches) {
    return (
      <div className="container mx-auto px-4 py-12 text-center">
        <h1 className="text-2xl font-bold mb-4">Aucun match à afficher</h1>
        <p className="text-slate-400 mb-6">
          Il n'y a pas de match prévu dans le futur pour le moment. Créez-en un via le formulaire ci-dessus.
        </p>
        <Button variant="primary" onClick={goBack}>
          Retour au tableau de bord
        </Button>
      </div>
    );
  }

  const addEvent = async () => {
    if (!selectedMatchId || !playerName.trim()) return;
    const action = (() => {
      if (eventType === 'goal') return eventTeam === 'A' ? 'goal_team_a' : 'goal_team_b';
      if (eventType === 'yellow_card') return eventTeam === 'A' ? 'yellow_team_a' : 'yellow_team_b';
      if (eventType === 'red_card') return eventTeam === 'A' ? 'red_team_a' : 'red_team_b';
      if (eventType === 'substitution') return eventTeam === 'A' ? 'substitution_team_a' : 'substitution_team_b';
      return null;
    })();

    if (!action) return;

    await performAction(selectedMatchId, action);
    setPlayerName('');
    setAssistName('');
    setPlayerOut('');
  };

  const clearEvents = async () => {
    if (!selectedMatchId) return;
    await loadMatch(selectedMatchId);
  };

  const deleteAllScheduledMatches = async () => {
    if (!window.confirm('Supprimer tous les matchs programmés ou en cours ? Cette action est irréversible.')) return;

    try {
      const res = await csrfFetch('/api/dashboard/admin/delete_matches/', {
        method: 'POST',
      });
      const data = await res.json();
      if (!res.ok) {
        alert(data.error || 'Échec de la suppression.');
        return;
      }

      const deletedIds = data.deleted_match_ids || [];
      setMatches((prev) => prev.filter((m) => !deletedIds.includes(m.id)));
      if (deletedIds.includes(Number(selectedMatchId))) {
        setSelectedMatchId(null);
        setSelectedMatch(null);
      }
    } catch (err) {
      console.error(err);
      alert('Une erreur est survenue lors de la suppression.');
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <Button variant="ghost" onClick={goBack} className="mb-2">
            <span className="material-symbols-outlined text-base mr-2">arrow_back</span>
            Retour
          </Button>
          <h1 className="font-heading text-3xl font-bold text-gradient-gold">Panneau Admin</h1>
          <p className="text-muted-foreground text-sm">Gestion des matchs en temps réel</p>
        </div>
        <Button variant="outline" onClick={logout}>
          Déconnexion
        </Button>
      </div>

      <div className="mb-8">
        <div className="bg-slate-900/30 border border-slate-800 rounded-xl p-6 mb-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-white">Créer un match</h2>
              <p className="text-slate-400 text-sm">Choisissez deux équipes et une date pour planifier un nouveau match.</p>
            </div>
            <div>
              <Button variant="primary" onClick={createMatch}>
                <span className="material-symbols-outlined text-base mr-2">add</span>
                Créer
              </Button>
            </div>
          </div>

          {createMatchError && <p className="mt-3 text-sm text-red-400">{createMatchError}</p>}
          {createMatchSuccess && <p className="mt-3 text-sm text-emerald-400">{createMatchSuccess}</p>}

          <div className="grid gap-4 mt-5 md:grid-cols-4">
            <div>
              <label className="text-xs text-slate-400 uppercase font-semibold mb-1 block">Équipe A</label>
              <Select value={newMatchTeamA} onValueChange={setNewMatchTeamA}>
                <option value="">Sélectionner</option>
                {teams.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name}
                  </option>
                ))}
              </Select>
            </div>
            <div>
              <label className="text-xs text-slate-400 uppercase font-semibold mb-1 block">Équipe B</label>
              <Select value={newMatchTeamB} onValueChange={setNewMatchTeamB}>
                <option value="">Sélectionner</option>
                {teams.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name}
                  </option>
                ))}
              </Select>
            </div>
            <div className="md:col-span-2">
              <label className="text-xs text-slate-400 uppercase font-semibold mb-1 block">Date & heure</label>
              <Input
                type="datetime-local"
                value={newMatchDate}
                onChange={(e) => setNewMatchDate(e.target.value)}
                placeholder="2026-04-25T16:00"
              />
            </div>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="flex-1">
            <label className="text-sm text-muted-foreground mb-2 block">Choisir un match</label>
            <Select value={selectedMatchId || ''} onValueChange={(v) => setSelectedMatchId(v)}>
              <option value="">-- Sélectionner --</option>
              {matches.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.team_a?.name || 'A'} vs {m.team_b?.name || 'B'} ({m.date || 'Date inconnue'})
                </option>
              ))}
            </Select>
          </div>
          <div className="flex gap-2">
            <Button
              variant="primary"
              onClick={() => performAction(selectedMatchId, 'start_match')}
              disabled={!selectedMatchId}
            >
              ▶️ Lancer le direct
            </Button>
            <Button
              variant="secondary"
              onClick={() => performAction(selectedMatchId, 'pause_match')}
              disabled={!selectedMatchId}
            >
              ⏸️ Pause
            </Button>
            <Button
              variant="destructive"
              onClick={() => performAction(selectedMatchId, 'end_match')}
              disabled={!selectedMatchId}
            >
              ✅ Terminer
            </Button>
            <Button
              variant="destructive"
              onClick={deleteAllScheduledMatches}
              disabled={!activeMatches.length}
            >
              🗑️ Supprimer tous
            </Button>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2 mb-8">
        {matches.map((match) => {
          const isSelected = selectedMatchId === match.id;
          return (
            <Card
              key={match.id}
              className={`${match.status === 'finished' ? 'opacity-60' : ''} ${isSelected ? 'ring-2 ring-primary/60 bg-slate-900/60' : ''}`.trim()}
              onClick={() => setSelectedMatchId(match.id)}
              style={{ cursor: 'pointer' }}
            >
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-muted-foreground">{match.date || '---'}</span>
                  <MatchTimer
                    status={match.status || 'not_started'}
                    timerStartedAt={selectedMatch?.timerStartedAt}
                    timerOffset={selectedMatch?.timerOffset}
                  />
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between py-4">
                  <div className="text-center flex-1">
                    <p className="font-heading text-lg font-bold text-foreground">{match.team_a?.name || 'Équipe A'}</p>
                  </div>
                  <div className="text-center px-6">
                    <p className="font-heading text-4xl font-bold text-foreground">
                      {match.score_a ?? 0} - {match.score_b ?? 0}
                    </p>
                  </div>
                  <div className="text-center flex-1">
                    <p className="font-heading text-lg font-bold text-foreground">{match.team_b?.name || 'Équipe B'}</p>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-2 mb-3">
                  <span className="text-xs text-slate-400">Match ID : {match.id}</span>
                  <Button
                    size="sm"
                    variant={isSelected ? 'secondary' : 'outline'}
                    onClick={(e) => {
                      e.stopPropagation();
                      setSelectedMatchId(match.id);
                    }}
                  >
                    {isSelected ? 'Sélectionné' : 'Sélectionner'}
                  </Button>
                </div>

                <Button
                  className="w-full mb-3"
                  variant={isSelected ? 'secondary' : 'primary'}
                  onClick={(e) => {
                    e.stopPropagation();
                    setSelectedMatchId(match.id);
                  }}
                >
                  {isSelected ? 'Ce match est actif' : 'Sélectionner ce match'}
                </Button>

                <div className="flex flex-wrap gap-2 mt-2">
                  {match.status === 'upcoming' && (
                    <Button size="sm" onClick={() => performAction(match.id, 'start_match')}>
                      <span className="material-symbols-outlined text-base mr-2">play_arrow</span>
                      Lancer le match
                    </Button>
                  )}
                  {match.status === 'live' && (
                    <>
                      <Button size="sm" variant="secondary" onClick={() => performAction(match.id, 'pause_match')}>
                        <span className="material-symbols-outlined text-base mr-2">pause</span>
                        Mi-temps
                      </Button>
                      <Button size="sm" variant="destructive" onClick={() => performAction(match.id, 'end_match')}>
                        <span className="material-symbols-outlined text-base mr-2">stop_circle</span>
                        Terminer
                      </Button>
                    </>
                  )}
                  {match.status === 'paused' && (
                    <Button size="sm" onClick={() => performAction(match.id, 'resume_match')}>
                      <span className="material-symbols-outlined text-base mr-2">play_arrow</span>
                      Reprendre
                    </Button>
                  )}

                  {match.status === 'finished' && (
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={(e) => {
                        e.stopPropagation();
                        if (window.confirm('Supprimer ce match définitivement ?')) {
                          performAction(match.id, 'delete_match');
                        }
                      }}
                    >
                      <span className="material-symbols-outlined text-base mr-2">delete</span>
                      Supprimer
                    </Button>
                  )}
                </div>

                {selectedMatch && selectedMatch.events?.length > 0 && selectedMatch.id === match.id && (
                  <div className="mt-4 space-y-1 max-h-32 overflow-y-auto">
                    {selectedMatch.events.map((evt) => (
                      <div key={evt.id} className="flex items-center gap-2 text-xs text-muted-foreground">
                        <span className="font-mono text-foreground">{evt.minute}'</span>
                        <span>{MatchEventIcon({ type: evt.type })}</span>
                        <span className="text-foreground">{evt.playerName || 'N/A'}</span>
                        <span>({evt.team === 'A' ? match.team_a?.name : match.team_b?.name})</span>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="font-heading text-xl">
            <span className="material-symbols-outlined text-base mr-2">add</span>
            Ajouter un événement
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div>
              <label className="text-sm text-muted-foreground mb-1 block">Match</label>
              <div className="px-3 py-2 bg-slate-950 border border-slate-800 rounded-lg text-white">
                {selectedMatch ? (
                  <>
                    <span className="font-semibold">{selectedMatch.teamA}</span> vs <span className="font-semibold">{selectedMatch.teamB}</span>
                  </>
                ) : (
                  <span className="text-slate-500">Aucun match sélectionné</span>
                )}
              </div>
            </div>

            <div>
              <label className="text-sm text-muted-foreground mb-1 block">Type</label>
              <Select value={eventType} onValueChange={(v) => setEventType(v)}>
                <option value="goal">⚽ But</option>
                <option value="yellow_card">🟨 Carton Jaune</option>
                <option value="red_card">🟥 Carton Rouge</option>
                <option value="substitution">🔄 Remplacement</option>
              </Select>
            </div>

            <div>
              <label className="text-sm text-muted-foreground mb-1 block">Équipe</label>
              <Select value={eventTeam} onValueChange={(v) => setEventTeam(v)}>
                <option value="A">{selectedMatch?.teamA || 'Équipe A'}</option>
                <option value="B">{selectedMatch?.teamB || 'Équipe B'}</option>
              </Select>
            </div>

            <div>
              <label className="text-sm text-muted-foreground mb-1 block">Joueur</label>
              <Input
                placeholder="Nom du joueur"
                value={playerName}
                onChange={(e) => setPlayerName(e.target.value)}
              />
            </div>

            {eventType === 'goal' && (
              <div>
                <label className="text-sm text-muted-foreground mb-1 block">Passeur (optionnel)</label>
                <Input
                  placeholder="Nom du passeur"
                  value={assistName}
                  onChange={(e) => setAssistName(e.target.value)}
                />
              </div>
            )}

            {eventType === 'substitution' && (
              <div>
                <label className="text-sm text-muted-foreground mb-1 block">Joueur sortant</label>
                <Input
                  placeholder="Nom du joueur sortant"
                  value={playerOut}
                  onChange={(e) => setPlayerOut(e.target.value)}
                />
              </div>
            )}
          </div>

          <div className="flex flex-wrap gap-3 mt-4">
            <Button className="flex-1" onClick={addEvent} disabled={!selectedMatchId || !playerName.trim()}>
              <span className="material-symbols-outlined text-base mr-2">add</span>
              Ajouter
            </Button>
            <Button
              className="flex-1"
              variant="outline"
              onClick={clearEvents}
              disabled={!selectedMatchId}
            >
              <span className="material-symbols-outlined text-base mr-2">cleaning_services</span>
              Rafraîchir événements
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

// Hydrate into the DOM
const rootNode = document.getElementById('admin-dashboard-root');
if (rootNode) {
  try {
    const root = ReactDOM.createRoot(rootNode);
    root.render(<AdminPanel />);
  } catch (err) {
    console.error('AdminPanel render failed', err);
    rootNode.innerHTML = `
      <div class="p-8 text-center">
        <p class="text-xl font-bold text-red-500">Erreur d'affichage</p>
        <pre class="text-xs text-left mt-4 bg-black/20 p-3 rounded text-left">${err.message}</pre>
        <p class="mt-2 text-sm text-slate-400">Ouvrez la console du navigateur (F12) pour plus de détails.</p>
      </div>
    `;
  }
}
