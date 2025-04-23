# Coordinated Quadcopter Flight with Lighthouse Positioning System and Crazyflie Quadcopter

**Development:** Konrad Postel & Jonas Schwarzenberger  
**Supervision:** Prof. Dr.-Ing T. Zaiczek & Dipl.-Ing. (FH) M. Eckart

## About the project

This project was created as the examination on a 7th-Semester project at HTW Dresden. The goal was the setup, commissioning of the Crazyflie system using the Lighthouse Positioning system and the documentation of said things. The system as a whole later should be usable as a demonstrator for swarm flight at events, which lead to the development of some swarm flight patterns.

## Contents

This repository contains the following:

- Documentation as single files on many topics
- Scripts for flight of single CFs (/src/single_flight)
- Scripts for flight of a CF swarm (/src/swarm_flight)
- Scripts for a 2min choreography flight of a swarm (/src/choreography) and a video of said flight (/video)
- Scripts for demonstration of ring and buzzer deck usage (/src/deck)
- Debugging, testing and demonstration scripts (/src/testing)
- Used repositories for documentation or dependency as submodules (/lib)

## Prerequisits

Due to the expandability and the intended usage as a demonstrator by personel that isnt incorperated into the domain, the code was written with a focus on clarity and overviewability, not on performance, optimal quality or perfect workings. Keep in mind that the code here was just the stairway to achieve a goal, not necessarily a goal itself. Also, coding work has been splitted, so code styles may vary.  
Contribution to this work is absolutely welcomed, so if there are any questions, just reach out.

## License

Considering the little available documentation on the matter at the time of writing this, we wanted to provide some kind of resource for the community working with this system, so we made it open source.  
This project is licensed under the terms of the MIT open source license. Please refer to [MIT](LICENSE) for the full terms.
