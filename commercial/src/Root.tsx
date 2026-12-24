import {Composition} from 'remotion';
import {Commercial} from './Commercial';
export const Root = () => (
  <Composition id="Commercial" component={Commercial} durationInFrames={1800} fps={30} width={1080} height={1920} />
);
