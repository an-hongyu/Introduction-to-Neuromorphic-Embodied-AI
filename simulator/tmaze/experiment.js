/* T-maze adapter for the shared experiment record; also usable without a DOM. */
(function (root, factory) {
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = factory(require('../../assets/experiment-export.js'), require('./engine.js'));
  } else {
    root.BrainXExperiment = factory(root.NEAIExperimentExport, root.BrainX);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function (Exporter, EngineAPI) {
  'use strict';

  const RASTER_SCOPE = 'Only the most recent 4 simulated seconds of spike events are retained. The full sampled trajectory, occupancy maps, aggregate counts, and final rates are included.';

  function activeModel(snapshot) {
    const config = snapshot.spatial?.config || {};
    const supplied = snapshot.model || {};
    const lidar = snapshot.nNeurons ?? supplied.lidar_neurons ?? null;
    const grid = config.n_grid ?? supplied.grid_neurons ?? null;
    const place = config.n_place ?? supplied.place_neurons ?? null;
    const spatial = grid !== null && place !== null ? grid + place : null;
    return {
      ...supplied,
      neurons: lidar,
      lidar_neurons: lidar,
      grid_neurons: grid,
      place_neurons: place,
      spatial_neurons: spatial,
      total_neurons: lidar !== null && spatial !== null ? lidar + spatial : null,
      place_mode: snapshot.spatial?.place_mode ?? supplied.place_mode ?? null,
      grid_trace_tau_s: snapshot.spatial?.neural_parameters?.presynaptic_trace_tau_s ?? supplied.grid_trace_tau_s ?? null,
    };
  }

  function makeRecord(snapshot, view = {}) {
    if (!snapshot || typeof snapshot !== 'object') throw new Error('An experiment snapshot is required.');
    if (!Exporter?.makeRecord) throw new Error('The experiment save module is unavailable.');
    const model = activeModel(snapshot);
    const spatial = snapshot.spatial || {};
    const session = snapshot.session || {};
    const browser = snapshot.source === 'browser';
    const limitations = [RASTER_SCOPE];
    if (browser) {
      limitations.push('Browser kinematics and synthetic ranges; no Gazebo, ROS, or Nengo runtime is used.');
      limitations.push('Known-map navigation and privileged map-position inputs; no path integration, online synaptic learning, or multisensory gating.');
    } else {
      limitations.push('External telemetry is saved as supplied; missing backend parameters and reset provenance remain unspecified.');
    }

    const record = Exporter.makeRecord({
      experiment: {id: 'tmaze-neural-lab', title: 'T-maze neural laboratory', kind: browser ? 'simulation' : 'robot-telemetry'},
      provenance: {
        source: snapshot.source ?? null,
        implementation: browser ? ['simulator/tmaze/engine.js', 'simulator/tmaze/spatial.js'] : null,
        reset_history: session.reset_history ?? null,
      },
      configuration: {
        seed: snapshot.seed ?? null,
        duration_s: snapshot.duration ?? null,
        model,
        spatial: {
          ...spatial.config,
          place_mode: spatial.place_mode ?? null,
          neural_parameters: spatial.neural_parameters ?? null,
          grid_to_place_mapping: spatial.grid_to_place_mapping ?? null,
        },
        environment: browser ? {
          walls_m: EngineAPI.WALLS,
          start_pose_m_rad: [0, 0, Math.PI / 2],
          navigation: 'Visit both arm ends, then coverage-biased random targets on a known map.',
        } : null,
        view,
      },
      protocol: {
        reset_policy: session.reset_policy ?? null,
        session_index: session.index ?? null,
        rate_window_s: snapshot.window ?? null,
        raster_window_s: 4,
        raster_scope: RASTER_SCOPE,
        trajectory_definition: 'Sampled [simulation seconds, x metres, y metres, yaw radians].',
        spatial_map_definition: spatial.map_definition ?? null,
      },
      state: {
        source: snapshot.source ?? null,
        status: snapshot.status ?? null,
        time_s: snapshot.time ?? null,
        spatial_time_s: spatial.time_s ?? null,
        pose_m_rad: snapshot.pose ?? null,
        target_m: snapshot.target ?? null,
        route_m: snapshot.route ?? null,
        scan_status: snapshot.scanStatus ?? null,
        scan_age_s: snapshot.scanAge ?? null,
      },
      results: {
        path_m: snapshot.path ?? null,
        reward_entries: snapshot.rewards ?? null,
        coverage: snapshot.coverage ?? null,
        coverage_cells: snapshot.cells ?? null,
        coverage_history: snapshot.coverageHistory ?? null,
        trajectory: snapshot.trajectory ?? null,
        lidar: {
          ranges_m: snapshot.ranges ?? null,
          target_rates_hz: snapshot.targets ?? null,
          observed_rates_hz: snapshot.rates ?? null,
          recent_spikes: snapshot.spikes ?? null,
          total_spikes: snapshot.totalSpikes ?? null,
        },
        spatial: {
          target_rates_hz: spatial.targets_hz ?? null,
          observed_rates_hz: spatial.rates_hz ?? null,
          recent_spikes: spatial.spikes ?? null,
          counts: spatial.counts ?? null,
          total_spikes: spatial.total_spikes ?? null,
          maps: spatial.maps ?? null,
          map_grid: spatial.map_grid ?? null,
          grid_trace_hz: spatial.grid_trace_hz ?? null,
        },
      },
      limitations,
    });

    // Keep existing analysis fields while the common envelope is authoritative.
    // Copy the complete snapshot so later simulation steps cannot change a saved record.
    const legacy = JSON.parse(JSON.stringify(snapshot));
    return {...legacy, ...record, model: record.configuration.model,
      legacy_schema: 'brainx-interactive-36-v1', exportedAt: record.exported_at, rasterScope: RASTER_SCOPE};
  }

  return {makeRecord, activeModel, RASTER_SCOPE};
});
