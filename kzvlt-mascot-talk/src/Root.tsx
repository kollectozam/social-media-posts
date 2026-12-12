import React from "react";
import { Composition } from "remotion";
import { KzvltMascotTalk } from "./Composition";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="KzvltMascotTalk"
        component={KzvltMascotTalk}
        durationInFrames={825}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
