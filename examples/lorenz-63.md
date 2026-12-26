# Lorenz–63 and sensitivity to initial conditions

[![Two trajectories occupy opposite lobes at model time 30.](../figures/lorenz-preview.png)](../figures/lorenz-63.mp4)

[Watch or download the animation](../figures/lorenz-63.mp4) · [Python source](lorenz_video.py)

Both runs use the classical fourth-order Runge–Kutta method with a step of 0.01 for 6,500 steps. The parameters are σ = 10, ρ = 28 and β = 8/3. Only the initial x coordinate changes.

| Run | Initial state | Marker |
| --- | --- | --- |
| A | (1, 1, 1) | Orange circle |
| B | (1.000001, 1, 1) | Teal diamond |

The left panel projects the trajectories onto the x–z plane. The pale curves provide a fixed backdrop from the later trajectories. The right panel tracks Euclidean distance in all three coordinates on a logarithmic scale. Playback slows near the first crossing and pauses at two points. The integration step stays fixed.

At model time 24.56 the sampled distance first crosses one unit. At time 30 it is about 33.6 units. The distance can shrink again as the trajectories return to the same region.

These times describe this particular numerical experiment. To test repeatability, rerun A with identical inputs and compare the saved states. To test a claim about long-run statistics, specify the observable, averaging window and uncertainty criterion separately.

## Regenerate the movie

Use Python with NumPy and Matplotlib, and install FFmpeg with the libx264 encoder. From the repository root, run the following to create a separate local copy.

```bash
python examples/lorenz_video.py /tmp/lorenz-63.mp4
```
