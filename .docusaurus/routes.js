import React from 'react';
import ComponentCreator from '@docusaurus/ComponentCreator';

export default [
  {
    path: '/__docusaurus/debug',
    component: ComponentCreator('/__docusaurus/debug', '5ff'),
    exact: true
  },
  {
    path: '/__docusaurus/debug/config',
    component: ComponentCreator('/__docusaurus/debug/config', '5ba'),
    exact: true
  },
  {
    path: '/__docusaurus/debug/content',
    component: ComponentCreator('/__docusaurus/debug/content', 'a2b'),
    exact: true
  },
  {
    path: '/__docusaurus/debug/globalData',
    component: ComponentCreator('/__docusaurus/debug/globalData', 'c3c'),
    exact: true
  },
  {
    path: '/__docusaurus/debug/metadata',
    component: ComponentCreator('/__docusaurus/debug/metadata', '156'),
    exact: true
  },
  {
    path: '/__docusaurus/debug/registry',
    component: ComponentCreator('/__docusaurus/debug/registry', '88c'),
    exact: true
  },
  {
    path: '/__docusaurus/debug/routes',
    component: ComponentCreator('/__docusaurus/debug/routes', '000'),
    exact: true
  },
  {
    path: '/chapters',
    component: ComponentCreator('/chapters', 'afd'),
    routes: [
      {
        path: '/chapters',
        component: ComponentCreator('/chapters', 'd19'),
        routes: [
          {
            path: '/chapters',
            component: ComponentCreator('/chapters', '4bc'),
            routes: [
              {
                path: '/chapters/artificial-intelligence-in-robotics',
                component: ComponentCreator('/chapters/artificial-intelligence-in-robotics', 'b96'),
                exact: true,
                sidebar: "tutorialSidebar"
              },
              {
                path: '/chapters/chapters/artificial-intelligence-in-robotics',
                component: ComponentCreator('/chapters/chapters/artificial-intelligence-in-robotics', 'e8b'),
                exact: true
              },
              {
                path: '/chapters/chapters/control-systems-for-robotic-manipulators',
                component: ComponentCreator('/chapters/chapters/control-systems-for-robotic-manipulators', 'a2d'),
                exact: true
              },
              {
                path: '/chapters/chapters/introduction-to-robot-kinematics',
                component: ComponentCreator('/chapters/chapters/introduction-to-robot-kinematics', '03b'),
                exact: true
              },
              {
                path: '/chapters/chapters/motion-planning-and-collision-avoidance',
                component: ComponentCreator('/chapters/chapters/motion-planning-and-collision-avoidance', 'a35'),
                exact: true
              },
              {
                path: '/chapters/chapters/sensor-technology-and-fusion',
                component: ComponentCreator('/chapters/chapters/sensor-technology-and-fusion', '4ba'),
                exact: true
              },
              {
                path: '/chapters/control-systems-for-robotic-manipulators',
                component: ComponentCreator('/chapters/control-systems-for-robotic-manipulators', '498'),
                exact: true,
                sidebar: "tutorialSidebar"
              },
              {
                path: '/chapters/intro',
                component: ComponentCreator('/chapters/intro', '0fb'),
                exact: true,
                sidebar: "tutorialSidebar"
              },
              {
                path: '/chapters/introduction-to-robot-kinematics',
                component: ComponentCreator('/chapters/introduction-to-robot-kinematics', '4c8'),
                exact: true,
                sidebar: "tutorialSidebar"
              },
              {
                path: '/chapters/motion-planning-and-collision-avoidance',
                component: ComponentCreator('/chapters/motion-planning-and-collision-avoidance', '01e'),
                exact: true,
                sidebar: "tutorialSidebar"
              },
              {
                path: '/chapters/sensor-technology-and-fusion',
                component: ComponentCreator('/chapters/sensor-technology-and-fusion', '058'),
                exact: true,
                sidebar: "tutorialSidebar"
              }
            ]
          }
        ]
      }
    ]
  },
  {
    path: '*',
    component: ComponentCreator('*'),
  },
];
