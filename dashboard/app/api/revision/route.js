import { onBoard } from "../../lib/ssh";
import { byId } from "../../lib/hosts";

export const dynamic = "force-dynamic";

// The revision chain (benchmark/revision_runs/run_all.sh) runs outside the job
// queue, so the queue page cannot see it; revision_status.py reports it.
export async function GET() {
  const box = byId("jetson");
  const r = await onBoard(box, "revision_status.py", [], { timeout: 20000 });
  return Response.json({ ts: Date.now(), label: box.label, ...r });
}
