import { Composition } from "remotion";
import { Golpe, DURG, Nasce, Braco, Manicure, durP, FPS } from "./Edicao";
const c = { fps: FPS, width: 1080, height: 1920 };
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Golpe" component={Golpe} durationInFrames={DURG} {...c} />
    <Composition id="Nasce" component={Nasce} durationInFrames={durP("nasce")} {...c} />
    <Composition id="Braco" component={Braco} durationInFrames={durP("braco")} {...c} />
    <Composition id="Manicure" component={Manicure} durationInFrames={durP("manicure")} {...c} />
  </>
);
