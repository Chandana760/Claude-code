"""Render the film's frames and mux with the score.  usage: python3 render.py W H out.mp4"""
import sys, subprocess, os
from multiprocessing import Pool
import numpy as np

W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
SS = int(os.environ.get('SS', '2'))


def frame(i):
    import film
    return np.asarray(film.render(i / film.FPS, W, H, SS)).tobytes()


if __name__ == '__main__':
    import film
    n = int(round(film.DUR * film.FPS))
    if not os.path.exists('score.wav'):
        subprocess.run([sys.executable, 'sound.py'], check=True)
    enc = subprocess.Popen([
        'ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
        '-r', str(film.FPS), '-i', '-', '-i', 'score.wav',
        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
        '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-c:a', 'aac', '-b:a', '192k', '-t', str(film.DUR), '-movflags', '+faststart', OUT],
        stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, buf in enumerate(pool.imap(frame, range(n), chunksize=2)):
            enc.stdin.write(buf)
            if k % 24 == 0:
                print('frame', k, flush=True)
    enc.stdin.close()
    enc.wait()
    print('done', OUT)
