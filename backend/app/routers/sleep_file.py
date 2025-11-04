from typing import Optional
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User, DailyRecord, SleepReport
import tempfile, os
import numpy as np
import mne
import yasa
from ..services.sleep import predict_sleep_stage

router = APIRouter()

def _select_eeg_channel(raw: mne.io.BaseRaw) -> Optional[str]:
    picks = mne.pick_types(raw.info, eeg=True, eog=False, emg=False)
    if len(picks) == 0:
        return None
    return raw.ch_names[picks[0]]

@router.post("/analyze_edf")
async def analyze_edf(file: UploadFile = File(...), session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    if not file.filename.lower().endswith('.edf'):
        raise HTTPException(status_code=400, detail="Please upload an EDF file")

    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, file.filename)
        with open(path, 'wb') as f:
            content = await file.read()
            f.write(content)

        try:
            raw = mne.io.read_raw_edf(path, preload=True, verbose=False)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to read EDF: {e}")

        ch = _select_eeg_channel(raw)
        if ch is None:
            raise HTTPException(status_code=400, detail="No EEG channel found in EDF")

        # Target sampling rate to 100 Hz → 30s epochs → 3000 samples per epoch
        raw.pick([ch])
        raw.resample(100, npad="auto")
        data = raw.get_data()[0]  # 1D

        epoch_len_s = 30
        samples_per_epoch = 100 * epoch_len_s
        n_epochs = int(len(data) // samples_per_epoch)
        if n_epochs == 0:
            raise HTTPException(status_code=400, detail="Recording too short for 30s epochs")
        data = data[: n_epochs * samples_per_epoch]
        epochs = data.reshape(n_epochs, samples_per_epoch)

        # Predict per-epoch stages with your model
        try:
            preds = []
            for i, ep in enumerate(epochs):
                try:
                    pred = predict_sleep_stage(ep.astype(np.float32))
                    preds.append(pred)
                except Exception as e:
                    print(f"[ERROR] Prediction failed for epoch {i}: {e}")
                    preds.append(-1)  # placeholder for failed epoch

            # Basic sanity logs
            print(f"[DEBUG] Total epochs: {len(epochs)}")
            print(f"[DEBUG] Sample predictions (first 10): {preds[:10]}")

            if len(set(preds)) <= 1:
                print("[WARN] All predictions identical — possible model issue")

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Model prediction loop failed: {e}")

        hypno = np.array(preds, dtype=int)


        # Optional simple smoothing to reduce spurious flips
        def smooth_mode(arr: np.ndarray, win: int = 5) -> np.ndarray:
            n = len(arr)
            if win < 2:
                return arr
            half = win // 2
            out = arr.copy()
            for i in range(n):
                s = max(0, i - half)
                e = min(n, i + half + 1)
                window = arr[s:e]
                vals, counts = np.unique(window, return_counts=True)
                out[i] = vals[np.argmax(counts)]
            return out

        hypno = smooth_mode(hypno, win=5)

        # Compute sleep statistics with YASA if any sleep stages detected (>0)
        # sf_hyp in epochs/hour: 3600 / epoch_len_s
        if np.any(hypno > 0):
            try:
                stats = yasa.sleep_statistics(hypno, sf_hyp=3600/epoch_len_s)
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Metrics computation failed: {e}")
            se = float(stats.get('SE', 0))
            waso = float(stats.get('WASO_min', 0))
            score = max(0.0, min(100.0, se - 0.2 * min(waso, 120)))
        else:
            # Fallback when model predicts all Wake
            stats = {
                'TIB_min': n_epochs * epoch_len_s / 60.0,
                'TST_min': 0.0,
                'SE': 0.0,
                'WASO_min': n_epochs * epoch_len_s / 60.0,
                'N1_min': 0.0,
                'N2_min': 0.0,
                'N3_min': 0.0,
                'REM_min': 0.0,
            }
            score = 0.0

        record = DailyRecord(user_id=current_user.id)
        session.add(record)
        session.commit()
        session.refresh(record)

        import json
        report = SleepReport(
            record_id=record.id,
            score=score,
            total_sleep_minutes=float(stats.get('TST_min', 0)),
            rem_minutes=float(stats.get('REM_min', 0)),
            deep_minutes=float(stats.get('N3_min', 0)),
            light_minutes=float(stats.get('N1_min', 0) + stats.get('N2_min', 0)),
            wake_minutes=float(stats.get('WASO_min', 0)),
            metrics_json=json.dumps(stats),
        )
        session.add(report)
        session.commit()

        return {
            "record_id": record.id,
            "epochs": int(n_epochs),
            "sleep_score": score,
            "stats": stats,
        }


