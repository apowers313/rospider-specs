# Notice

## Unofficial

This is an independent reference written by an owner of the robot. It is not affiliated
with, endorsed by or supported by Hiwonder. "Hiwonder", "ROSpider" and other product
names are trademarks of their owners and are used here only to identify the hardware and
software described. For support of the robot, contact its maker.

Provided as is, without warranty. Opening or reprogramming the robot can damage it or
injure you, and can end the maker's warranty.

## How the facts were obtained

By looking at, measuring and querying one robot that the author owns; by reading the
programs on that robot and the maker's published code, manuals and schematic; by examining
compiled files that the maker publishes: the control board's firmware file, the motion library
(`kinematics.so`), the speech package, the depth camera's library, and the phone and PC programs.
These were read, not run on a robot, except the depth camera's library, which was also run with the examined camera; single functions of the motion library were stepped through on
a computer to test the formulas of this spec. And by reading the published documents of the
makers of its parts. Each fact says which.

## Material that belongs to others

This is a reading of the terms published on 2026-12-28 and 2026-12-29, not legal advice. Terms depend on
where a file came from: the same file can be openly licensed in the maker's public
repository and restricted in the system image on the robot.

| Material | Terms found | What this repository does |
|---|---|---|
| The maker's public code repository (see [references](overview/references.md#maker-code)) | MIT license at its root; three packages state Apache-2.0; compiled third-party files in it may carry other terms | Prints interface definitions unchanged on a page, marked as the maker's, under [its license](LICENSES/MIT-Hiwonder.txt); holds unchanged copies of the 90 message and service definition files in `upstream/`, one folder for each package, each with the MIT license of the repository; `large_models_msgs`, whose own package file names Apache-2.0, also has the license file that lies in it; holds drawings of the frame's parts under `images/frame-and-legs/` whose outlines were measured from the shapes of the robot model in that repository, and some drawings in other folders that take sizes and places from it, each file saying so; cites other code by file and function; quotes short excerpts with credit |
| The maker's public code for its other robots, for example the [JetHexa](overview/references.md#maker-jethexa-source) | MIT license in the repositories used here | Writes out the steps of stored motions that lie in the JetHexa's repository too, in a notation of its own, and says where; otherwise links and cites. The text of that license is the same [MIT license](LICENSES/MIT-Hiwonder.txt) |
| Files that exist only on the robot's storage or in the maker's system image | The maker's notice says the image and source provided with the robot are for personal use and must not be shared | Describes in its own words what they do and where they are, and states the names, settings and single positions that other programs depend on; gives stored motions and calibrations of this kind only as descriptions or rounded numbers; copies no file; does not link to the image |
| What the programs on the robot, and libraries run with its parts, printed, under `evidence/` | Names and short texts belong to the makers of those programs; the Linux kernel and U-Boot are under the GPL, version 2 | Holds lists of names, versions, sizes, checksums and settings, selected lines of what programs and the kernel wrote into their logs, and single properties of the device tree, cleaned; the robot model that one program prints is left out |
| The maker's manual, on the web and as PDF files, and its product pages | No license found | Restates facts in its own words with the section cited; quotes a sentence only where the exact wording matters |
| The maker's schematic | No license found | Restates connections as tables and draws its own diagrams; links to the maker's file |
| The maker's pictures | No license found | Shows and traces none; states sizes and places read from them, and says so. Photographs, when there are any, are the author's own |
| The maker's download folders: guides, 3-D models, simulation package, microphone and camera software, phone and PC programs (see [the maker's material](overview/maker-material.md)) | None found on the folders. A notice in the robot's folder limits the system image and the source code given to customers to personal use. Single files may carry other terms | Links each item, with the size and checksum of the edition read where that is known; restates what was learned; stores none |
| Control board firmware file | No license found | Links it, with its size and checksum; restates in its own words what its bytes show; stores neither the file nor a listing made from it |
| Lessons, schematics and firmware source projects of the maker's general-purpose control board | None found; libraries inside the projects have terms of their own | Links them; restates facts, marked as not established for this robot's board; copies no code and no drawing |
| Compiled libraries, speech software and neural-network models shipped with the robot | Various; several belong to third parties | Describes the interface and restates single facts read from the files; stores none |
| Copies of the maker's or a part maker's files that third parties published | As each entry in [references](overview/references.md) says; for some no license was found | Links them only as the source of a fact; stores none |
| Data sheets and manuals of off-the-shelf parts | All rights reserved by their publishers | Links by document number and revision; restates the values it uses |

If you hold rights in something here and want it changed or removed, open an issue.
