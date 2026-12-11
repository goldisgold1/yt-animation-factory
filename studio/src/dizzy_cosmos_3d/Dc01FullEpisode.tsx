import React from 'react';
import { EpisodeTimelineVideo } from './compiler/EpisodeTimelineVideo';
import { DC01_TIMELINE } from './dc01Timeline';

export const Dc01FullEpisode: React.FC = () => {
  return <EpisodeTimelineVideo timeline={DC01_TIMELINE} />;
};
