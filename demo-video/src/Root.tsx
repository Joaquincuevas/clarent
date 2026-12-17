import React from "react";
import { Audio, Composition, Series, staticFile } from "remotion";
import { DURATIONS, FPS, MUSIC_FILE, MUSIC_VOLUME } from "./data";
import {
  CloseScene,
  CommunityScene,
  ExampleScene,
  HowScene,
  MethodsScene,
  ProblemScene,
  RoadmapScene,
  WhatScene,
} from "./scenes";
import { STORY_DURATIONS, STORY_FPS } from "./story/data";
import { StoryAch, StoryClose, StoryKt, StoryProblem, StoryResult } from "./story/scenes";

const SCENES: [keyof typeof DURATIONS, React.FC][] = [
  ["problem", ProblemScene],
  ["what", WhatScene],
  ["how", HowScene],
  ["methods", MethodsScene],
  ["example", ExampleScene],
  ["roadmap", RoadmapScene],
  ["community", CommunityScene],
  ["close", CloseScene],
];

const total = Object.values(DURATIONS).reduce((a, b) => a + b, 0) * FPS;

const Demo: React.FC = () => (
  <>
    <Series>
      {SCENES.map(([key, Comp]) => (
        <Series.Sequence key={key} durationInFrames={DURATIONS[key] * FPS}>
          <Comp />
        </Series.Sequence>
      ))}
    </Series>
    {MUSIC_FILE && <Audio src={staticFile(MUSIC_FILE)} volume={MUSIC_VOLUME} />}
  </>
);

const STORY: [keyof typeof STORY_DURATIONS, React.FC][] = [
  ["problem", StoryProblem],
  ["ach", StoryAch],
  ["kt", StoryKt],
  ["result", StoryResult],
  ["close", StoryClose],
];
const storyTotal = Object.values(STORY_DURATIONS).reduce((a, b) => a + b, 0) * STORY_FPS;

const Story: React.FC = () => (
  <>
    <Series>
      {STORY.map(([key, Comp]) => (
        <Series.Sequence key={key} durationInFrames={STORY_DURATIONS[key] * STORY_FPS}>
          <Comp />
        </Series.Sequence>
      ))}
    </Series>
    {MUSIC_FILE && <Audio src={staticFile(MUSIC_FILE)} volume={MUSIC_VOLUME} />}
  </>
);

export const Root: React.FC = () => (
  <>
    <Composition id="ClarentDemo" component={Demo} durationInFrames={total} fps={FPS} width={1920} height={1080} />
    <Composition id="ClarentStory" component={Story} durationInFrames={storyTotal} fps={STORY_FPS} width={1080} height={1350} />
  </>
);
