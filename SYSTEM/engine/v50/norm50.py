"""trim, crop and sharpen the raw clips once: 24 fps source frames are played one to one at 30 fps, so motion stays even"""
import subprocess, sys, os
V = '/home/claude/v50/'
C = {'ten': (0, 5, 0, 0, 1), 'b29': (0, 4, 0, .035, .93), 'bikes': (0, 4, 0, 0, 1), 'dance': (0, 4, 0, 0, 1), 'kitchen': (0, 4, .035, .035, .93), 'road': (0, 4, 0, 0, 1), 'ship': (0, 4, 0, 0, 1), 'steppeblast': (0, 4, .035, .035, .93), 'tower': (0, 4, .035, .035, .93), 'write': (0, 4, 0, 0, 1),
     'airport': (0, 4.5, 0, 0, 1), 'camp': (0, 8, 0, 0, 1), 'cell': (0, 8, 0, 0, 1), 'gate': (0, 8, 0, 0, 1), 'girls': (1.5, 8, 0, 0, 1), 'morse': (0, 8, 0, 0, .90), 'phonebox': (0, 2.6, .05, .09, .90), 'pub': (0, 4, 0, 0, 1), 'shanghai': (0, 8, 0, 0, 1), 'torches': (3.6, 8, 0, 0, 1),
     'arrest': (0, 3.6, 0, 0, 1), 'hand': (0, 3.3, 0, 0, 1), 'release': (1, 5, 0, 0, 1), 'safe': (0, 5, 0, .10, .90), 'santafe': (0, 2.4, 0, .14, .56), 'steam': (0, 5, 0, 0, 1), 'tap': (0, 5, 0, 0, 1), 'walk': (0, 5, 0, 0, 1), 'sphere': (0, 5, 0, 0, 1), 'empty': (0, 5, 0, 0, 1)}
for n in (sys.argv[1:] or C):
    a, b, x, y, k = C[n]; f = f'crop=iw*{k}:ih*{k}:iw*{x}:ih*{y},setpts=N/30/TB,scale=1920:1080:flags=lanczos,unsharp=5:5:0.5:5:5:0'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', V + f'clips_raw/{n}.mp4', '-vf', f, '-r', '30', '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', V + f'clips/{n}.mp4'], check=True)
